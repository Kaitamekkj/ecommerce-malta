import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant
from app.models.stock import OrigemEstoque, StockItem
from app.models.user import User, UserTipo


@pytest.fixture()
def staff_headers(client, db_session):
    user = User(
        nome="Admin",
        email="a@malta.store",
        senha_hash=hash_password("admin12345"),
        tipo=UserTipo.ADMIN,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": user.email, "senha": "admin12345"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture()
def catalogo(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    ativo = Product(nome="Ativo", slug="ativo", categoria_id=cat.id, ativo=True)
    inativo = Product(nome="Inativo", slug="inativo", categoria_id=cat.id, ativo=False)
    db_session.add_all([ativo, inativo])
    db_session.flush()
    v = ProductVariant(produto_id=ativo.id, sku="A-1", preco_centavos=5000)
    db_session.add(v)
    db_session.flush()
    db_session.add(
        StockItem(variante_id=v.id, origem=OrigemEstoque.FISICO, quantidade=2, estoque_minimo=5)
    )
    db_session.commit()
    return cat


def test_dashboard_resumo(client, staff_headers, catalogo):
    resp = client.get("/api/admin/dashboard", headers=staff_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_produtos"] == 2
    assert body["produtos_ativos"] == 1
    assert body["alertas_estoque"] == 1  # estoque 2 <= minimo 5
    assert "aguardando_pagamento" in body["pedidos_por_status"]


def test_dashboard_exige_staff(client):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "c@malta.store", "senha": "senha12345"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    assert client.get("/api/admin/dashboard", headers=headers).status_code == 403


def test_admin_lista_produtos_incluindo_inativos(client, staff_headers, catalogo):
    resp = client.get("/api/admin/produtos", headers=staff_headers)
    assert resp.json()["total"] == 2  # público mostraria só 1

    publico = client.get("/api/produtos")
    assert publico.json()["total"] == 1
