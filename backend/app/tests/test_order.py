import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant
from app.models.customer import Address, CashbackEntry, Coupon, TipoCupom
from app.models.order import OrderStatus, PaymentStatus
from app.models.stock import OrigemEstoque, StockItem
from app.models.user import User, UserTipo


@pytest.fixture()
def cliente_headers(client):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "cli@malta.store", "senha": "senha12345"},
    )
    return {"Authorization": f"Bearer {reg.json()['access_token']}"}


@pytest.fixture()
def me(client, cliente_headers):
    return client.get("/api/auth/me", headers=cliente_headers).json()


@pytest.fixture()
def endereco(client, cliente_headers):
    return client.post(
        "/api/conta/enderecos",
        headers=cliente_headers,
        json={
            "apelido": "Casa",
            "cep": "01310100",
            "logradouro": "Av. Paulista",
            "numero": "1000",
            "bairro": "Bela Vista",
            "cidade": "São Paulo",
            "uf": "SP",
        },
    ).json()


@pytest.fixture()
def variante_com_estoque(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    prod = Product(nome="Perfume Malta", slug="perfume-malta", categoria_id=cat.id)
    db_session.add(prod)
    db_session.flush()
    v = ProductVariant(produto_id=prod.id, sku="P-1", preco_centavos=10000)
    db_session.add(v)
    db_session.flush()
    db_session.add(StockItem(variante_id=v.id, origem=OrigemEstoque.FISICO, quantidade=10))
    db_session.commit()
    return v


def _add_ao_carrinho(client, headers, variante_id, qtd=2):
    client.post(
        "/api/carrinho/itens", headers=headers, json={"variante_id": variante_id, "quantidade": qtd}
    )


def test_checkout_pix_cria_pedido_pendente_e_reserva_estoque(
    client, cliente_headers, endereco, variante_com_estoque
):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 2)
    resp = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    )
    assert resp.status_code == 201
    order = resp.json()
    assert order["status"] == "aguardando_pagamento"
    assert order["pagamento"]["status"] == "pendente"
    assert order["pagamento"]["pix_copia_cola"] is not None
    assert len(order["itens"]) == 1

    # estoque reservado (disponível caiu de 10 para 8)
    disp = client.get(f"/api/variantes/{variante_com_estoque.id}/disponibilidade").json()
    assert disp["disponivel"] == 8

    # carrinho foi esvaziado
    assert client.get("/api/carrinho", headers=cliente_headers).json()["itens"] == []


def test_webhook_aprovado_confirma_pedido_baixa_estoque_e_gera_cashback(
    client, cliente_headers, me, endereco, variante_com_estoque, db_session
):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 2)
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    ).json()

    resp = client.post(
        f"/api/pedidos/{order['id']}/simular-pagamento",
        headers=cliente_headers,
        json={"aprovar": True},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "pago"

    # estoque baixado de vez: 10 - 2 = 8 em mãos, 0 reservado
    disp = client.get(f"/api/variantes/{variante_com_estoque.id}/disponibilidade").json()
    assert disp["disponivel"] == 8

    # cashback de 2% do subtotal (20000) = 400
    saldo = client.get("/api/conta/cashback", headers=cliente_headers).json()
    assert saldo["saldo_centavos"] == 400


def test_webhook_idempotente(client, cliente_headers, endereco, variante_com_estoque):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    ).json()
    ref = order["pagamento"]["external_ref"]

    r1 = client.post("/api/webhooks/pagamento", json={"external_ref": ref, "status": "aprovado"})
    r2 = client.post("/api/webhooks/pagamento", json={"external_ref": ref, "status": "aprovado"})
    assert r1.status_code == 200 and r2.status_code == 200

    # cashback creditado uma única vez: 2% de 10000 = 200 (e não 400)
    saldo = client.get("/api/conta/cashback", headers=cliente_headers).json()
    assert saldo["saldo_centavos"] == 200


def test_cartao_par_aprova_na_hora(client, cliente_headers, endereco, variante_com_estoque):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    resp = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={
            "endereco_id": endereco["id"],
            "metodo": "cartao",
            "cartao": {
                "numero": "4111111111111112",
                "nome": "CLIENTE TESTE",
                "validade": "12/30",
                "cvv": "123",
            },
        },
    ).json()
    assert resp["status"] == "pago"
    assert resp["pagamento"]["status"] == "aprovado"


def test_cartao_impar_recusa_e_libera_reserva(
    client, cliente_headers, endereco, variante_com_estoque
):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 3)
    resp = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={
            "endereco_id": endereco["id"],
            "metodo": "cartao",
            "cartao": {
                "numero": "4111111111111111",
                "nome": "CLIENTE TESTE",
                "validade": "12/30",
                "cvv": "123",
            },
        },
    ).json()
    assert resp["status"] == "pagamento_recusado"
    # reserva liberada: disponível volta a 10
    disp = client.get(f"/api/variantes/{variante_com_estoque.id}/disponibilidade").json()
    assert disp["disponivel"] == 10


def test_checkout_carrinho_vazio_falha(client, cliente_headers, endereco):
    resp = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    )
    assert resp.status_code == 400


def test_checkout_endereco_de_outro_usuario_falha(
    client, cliente_headers, variante_com_estoque
):
    outro = client.post(
        "/api/auth/register",
        json={"nome": "Outro", "email": "outro@malta.store", "senha": "senha12345"},
    )
    outro_headers = {"Authorization": f"Bearer {outro.json()['access_token']}"}
    end_outro = client.post(
        "/api/conta/enderecos",
        headers=outro_headers,
        json={
            "apelido": "Casa",
            "cep": "01310100",
            "logradouro": "Rua X",
            "numero": "1",
            "bairro": "Centro",
            "cidade": "SP",
            "uf": "SP",
        },
    ).json()
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    resp = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": end_outro["id"], "metodo": "pix"},
    )
    assert resp.status_code == 404


def test_cupom_conta_uso_ao_pagar(
    client, cliente_headers, endereco, variante_com_estoque, db_session
):
    db_session.add(Coupon(codigo="OFF10", tipo=TipoCupom.PERCENTUAL, valor=1000))
    db_session.commit()
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    client.post("/api/carrinho/cupom", headers=cliente_headers, json={"codigo": "OFF10"})
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    ).json()
    assert order["cupom_codigo"] == "OFF10"
    assert order["total_centavos"] == 9000 + order["frete_centavos"]

    client.post(
        f"/api/pedidos/{order['id']}/simular-pagamento",
        headers=cliente_headers,
        json={"aprovar": True},
    )
    coupon = db_session.query(Coupon).filter(Coupon.codigo == "OFF10").first()
    assert coupon.usos == 1


def test_listar_e_ver_pedido(client, cliente_headers, endereco, variante_com_estoque):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "boleto"},
    ).json()
    assert order["pagamento"]["boleto_linha_digitavel"] is not None

    lista = client.get("/api/pedidos", headers=cliente_headers).json()
    assert len(lista) == 1
    assert lista[0]["id"] == order["id"]

    detalhe = client.get(f"/api/pedidos/{order['id']}", headers=cliente_headers)
    assert detalhe.status_code == 200


def test_pedido_de_outro_usuario_nao_visivel(client, cliente_headers, endereco, variante_com_estoque):
    _add_ao_carrinho(client, cliente_headers, variante_com_estoque.id, 1)
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": endereco["id"], "metodo": "pix"},
    ).json()
    outro = client.post(
        "/api/auth/register",
        json={"nome": "Outro", "email": "outro2@malta.store", "senha": "senha12345"},
    )
    outro_headers = {"Authorization": f"Bearer {outro.json()['access_token']}"}
    resp = client.get(f"/api/pedidos/{order['id']}", headers=outro_headers)
    assert resp.status_code == 404
