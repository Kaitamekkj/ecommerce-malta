import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductImage, ProductVariant
from app.models.customer import Coupon, TipoCupom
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
def variante(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    prod = Product(nome="Perfume Malta", slug="perfume-malta", categoria_id=cat.id)
    db_session.add(prod)
    db_session.flush()
    db_session.add(ProductImage(produto_id=prod.id, url="http://img/x.jpg"))
    v = ProductVariant(
        produto_id=prod.id, sku="P-1", preco_centavos=10000, atributos={"volume": "50ml"}
    )
    db_session.add(v)
    db_session.flush()
    # estoque físico de 10
    item = StockItem(variante_id=v.id, origem=OrigemEstoque.FISICO, quantidade=10)
    db_session.add(item)
    db_session.commit()
    return v


def test_carrinho_vazio(client, cliente_headers):
    resp = client.get("/api/carrinho", headers=cliente_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["itens"] == []
    assert body["total_centavos"] == 0
    assert body["total_itens"] == 0


def test_adicionar_item(client, cliente_headers, variante):
    resp = client.post(
        "/api/carrinho/itens",
        headers=cliente_headers,
        json={"variante_id": variante.id, "quantidade": 2},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["total_itens"] == 2
    assert body["subtotal_centavos"] == 20000
    assert body["itens"][0]["variante_label"] == "50ml"


def test_adicionar_mesmo_item_soma_quantidade(client, cliente_headers, variante):
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 2}
    )
    resp = client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 3}
    )
    assert resp.json()["total_itens"] == 5


def test_adicionar_alem_do_estoque_falha(client, cliente_headers, variante):
    resp = client.post(
        "/api/carrinho/itens",
        headers=cliente_headers,
        json={"variante_id": variante.id, "quantidade": 11},
    )
    assert resp.status_code == 409


def test_atualizar_quantidade(client, cliente_headers, variante):
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 2}
    )
    resp = client.put(
        f"/api/carrinho/itens/{variante.id}", headers=cliente_headers, json={"quantidade": 5}
    )
    assert resp.json()["total_itens"] == 5


def test_remover_item(client, cliente_headers, variante):
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 2}
    )
    resp = client.delete(f"/api/carrinho/itens/{variante.id}", headers=cliente_headers)
    assert resp.json()["itens"] == []


def test_cupom_percentual(client, cliente_headers, variante, db_session):
    db_session.add(Coupon(codigo="OFF10", tipo=TipoCupom.PERCENTUAL, valor=1000))
    db_session.commit()
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 2}
    )
    resp = client.post("/api/carrinho/cupom", headers=cliente_headers, json={"codigo": "off10"})
    body = resp.json()
    assert body["desconto_centavos"] == 2000  # 10% de 20000
    assert body["total_centavos"] == 18000 + body["frete_centavos"]


def test_cupom_fixo_e_remocao(client, cliente_headers, variante, db_session):
    db_session.add(Coupon(codigo="MENOS5", tipo=TipoCupom.FIXO, valor=500))
    db_session.commit()
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 1}
    )
    aplicado = client.post(
        "/api/carrinho/cupom", headers=cliente_headers, json={"codigo": "MENOS5"}
    ).json()
    assert aplicado["desconto_centavos"] == 500

    removido = client.delete("/api/carrinho/cupom", headers=cliente_headers).json()
    assert removido["desconto_centavos"] == 0
    assert removido["cupom"] is None


def test_cupom_abaixo_do_minimo_rejeitado(client, cliente_headers, variante, db_session):
    db_session.add(
        Coupon(codigo="MIN500", tipo=TipoCupom.FIXO, valor=1000, valor_minimo_centavos=50000)
    )
    db_session.commit()
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 1}
    )
    resp = client.post("/api/carrinho/cupom", headers=cliente_headers, json={"codigo": "MIN500"})
    assert resp.status_code == 400


def test_frete_gratis_acima_do_limite(client, cliente_headers, variante):
    # 10 unidades x R$100 = R$1000 > R$299 -> frete grátis
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 10}
    )
    body = client.post(
        "/api/carrinho/frete", headers=cliente_headers, json={"cep": "01310100"}
    ).json()
    assert body["frete_centavos"] == 0
    assert body["cep_frete"] == "01310100"


def test_frete_fixo_abaixo_do_limite(client, cliente_headers, variante):
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 1}
    )
    body = client.post(
        "/api/carrinho/frete", headers=cliente_headers, json={"cep": "01310100"}
    ).json()
    assert body["frete_centavos"] == 1990
    assert body["total_centavos"] == 10000 + 1990


def test_carrinho_exige_autenticacao(client):
    assert client.get("/api/carrinho").status_code == 401


def test_carrinho_isolado_por_usuario(client, cliente_headers, variante):
    client.post(
        "/api/carrinho/itens", headers=cliente_headers, json={"variante_id": variante.id, "quantidade": 2}
    )
    outro = client.post(
        "/api/auth/register",
        json={"nome": "Outro", "email": "outro@malta.store", "senha": "senha12345"},
    )
    headers2 = {"Authorization": f"Bearer {outro.json()['access_token']}"}
    resp = client.get("/api/carrinho", headers=headers2)
    assert resp.json()["itens"] == []
