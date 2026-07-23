import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant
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
def staff_headers(client, db_session):
    user = User(
        nome="Funcionário",
        email="func@malta.store",
        senha_hash=hash_password("func12345"),
        tipo=UserTipo.FUNCIONARIO,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": user.email, "senha": "func12345"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture()
def variante(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    prod = Product(nome="Perfume", slug="perfume", categoria_id=cat.id)
    db_session.add(prod)
    db_session.flush()
    v = ProductVariant(produto_id=prod.id, sku="P-1", preco_centavos=10000)
    db_session.add(v)
    db_session.flush()
    db_session.add(StockItem(variante_id=v.id, origem=OrigemEstoque.FISICO, quantidade=10))
    db_session.commit()
    return v


def _pedido_pago(client, cliente_headers, variante, qtd=2):
    client.post(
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
    )
    end = client.get("/api/conta/enderecos", headers=cliente_headers).json()[0]
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": qtd}
    )
    order = client.post(
        "/api/checkout",
        headers=cliente_headers,
        json={"endereco_id": end["id"], "metodo": "pix"},
    ).json()
    client.post(
        f"/api/pedidos/{order['id']}/simular-pagamento",
        headers=cliente_headers,
        json={"aprovar": True},
    )
    return order["id"]


def test_fluxo_completo_ate_entregue(client, cliente_headers, staff_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante)

    sep = client.post(f"/api/admin/pedidos/{oid}/separar", headers=staff_headers)
    assert sep.json()["status"] == "em_separacao"

    env = client.post(
        f"/api/admin/pedidos/{oid}/enviar",
        headers=staff_headers,
        json={"codigo_rastreio": "BR123456789", "transportadora": "Correios"},
    )
    assert env.json()["status"] == "enviado"
    assert env.json()["codigo_rastreio"] == "BR123456789"

    ent = client.post(f"/api/admin/pedidos/{oid}/entregar", headers=staff_headers)
    body = ent.json()
    assert body["status"] == "entregue"
    # timeline: criado, pago, separacao, enviado, entregue
    assert [e["status"] for e in body["eventos"]] == [
        "aguardando_pagamento",
        "pago",
        "em_separacao",
        "enviado",
        "entregue",
    ]


def test_transicao_invalida_bloqueada(client, cliente_headers, staff_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante)
    # pular separação e tentar entregar direto
    resp = client.post(f"/api/admin/pedidos/{oid}/entregar", headers=staff_headers)
    assert resp.status_code == 409


def test_cancelamento_restaura_estoque_e_reverte_cashback(
    client, cliente_headers, staff_headers, variante
):
    oid = _pedido_pago(client, cliente_headers, variante, qtd=2)
    # após pagamento: estoque 8, cashback 2% de 20000 = 400
    assert client.get(f"/api/variantes/{variante.id}/disponibilidade").json()["disponivel"] == 8
    assert client.get("/api/conta/cashback", headers=cliente_headers).json()["saldo_centavos"] == 400

    resp = client.post(
        f"/api/admin/pedidos/{oid}/cancelar", headers=staff_headers, json={"motivo": "Teste"}
    )
    assert resp.json()["status"] == "cancelado"
    assert resp.json()["pagamento"]["status"] == "estornado"

    # estoque restaurado para 10, cashback revertido para 0
    assert client.get(f"/api/variantes/{variante.id}/disponibilidade").json()["disponivel"] == 10
    assert client.get("/api/conta/cashback", headers=cliente_headers).json()["saldo_centavos"] == 0


def test_devolucao_apos_entrega(client, cliente_headers, staff_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante, qtd=1)
    client.post(f"/api/admin/pedidos/{oid}/separar", headers=staff_headers)
    client.post(
        f"/api/admin/pedidos/{oid}/enviar",
        headers=staff_headers,
        json={"codigo_rastreio": "BR1", "transportadora": "Correios"},
    )
    client.post(f"/api/admin/pedidos/{oid}/entregar", headers=staff_headers)

    resp = client.post(
        f"/api/admin/pedidos/{oid}/devolver", headers=staff_headers, json={"motivo": "Arrependimento"}
    )
    assert resp.json()["status"] == "devolvido"
    assert client.get(f"/api/variantes/{variante.id}/disponibilidade").json()["disponivel"] == 10


def test_cliente_cancela_proprio_pedido(client, cliente_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante, qtd=1)
    resp = client.post(f"/api/pedidos/{oid}/cancelar", headers=cliente_headers, json={})
    assert resp.status_code == 200
    assert resp.json()["status"] == "cancelado"


def test_cliente_nao_cancela_pedido_de_outro(client, cliente_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante, qtd=1)
    outro = client.post(
        "/api/auth/register",
        json={"nome": "Outro", "email": "outro@malta.store", "senha": "senha12345"},
    )
    outro_headers = {"Authorization": f"Bearer {outro.json()['access_token']}"}
    resp = client.post(f"/api/pedidos/{oid}/cancelar", headers=outro_headers, json={})
    assert resp.status_code == 404


def test_acoes_de_ciclo_exigem_staff(client, cliente_headers, variante):
    oid = _pedido_pago(client, cliente_headers, variante, qtd=1)
    resp = client.post(f"/api/admin/pedidos/{oid}/separar", headers=cliente_headers)
    assert resp.status_code == 403


def test_admin_lista_todos_os_pedidos(client, cliente_headers, staff_headers, variante):
    _pedido_pago(client, cliente_headers, variante, qtd=1)
    lista = client.get("/api/admin/pedidos", headers=staff_headers).json()
    assert len(lista) >= 1
