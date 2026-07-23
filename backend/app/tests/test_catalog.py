from datetime import datetime, timedelta, timezone

import pytest

from app.core.security import hash_password
from app.models.catalog import Brand, Category
from app.models.user import User, UserTipo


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
def categoria(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.commit()
    return cat


@pytest.fixture()
def produto_com_variante(client, staff_headers, categoria):
    prod = client.post(
        "/api/admin/produtos",
        headers=staff_headers,
        json={"nome": "Perfume Teste", "slug": "perfume-teste", "categoria_id": categoria.id},
    ).json()
    client.post(
        f"/api/admin/produtos/{prod['id']}/variantes",
        headers=staff_headers,
        json={"sku": "PERF-1", "preco_centavos": 10000},
    )
    return prod


def test_crud_produto_exige_permissao(client, categoria):
    resp = client.post(
        "/api/admin/produtos",
        json={"nome": "Sem Auth", "slug": "sem-auth", "categoria_id": categoria.id},
    )
    assert resp.status_code == 401


def test_cliente_nao_pode_criar_produto(client, categoria):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "c@malta.store", "senha": "senha12345"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    resp = client.post(
        "/api/admin/produtos",
        headers=headers,
        json={"nome": "Proibido", "slug": "proibido", "categoria_id": categoria.id},
    )
    assert resp.status_code == 403


def test_funcionario_cria_produto_com_variante(client, produto_com_variante):
    resp = client.get("/api/produtos/perfume-teste")
    assert resp.status_code == 200
    body = resp.json()
    assert body["nome"] == "Perfume Teste"
    assert len(body["variantes"]) == 1
    assert body["variantes"][0]["preco_vigente_centavos"] == 10000


def test_slug_duplicado_retorna_409(client, staff_headers, categoria, produto_com_variante):
    resp = client.post(
        "/api/admin/produtos",
        headers=staff_headers,
        json={"nome": "Outro", "slug": "perfume-teste", "categoria_id": categoria.id},
    )
    assert resp.status_code == 409


def test_sku_duplicado_retorna_409(client, staff_headers, produto_com_variante):
    resp = client.post(
        f"/api/admin/produtos/{produto_com_variante['id']}/variantes",
        headers=staff_headers,
        json={"sku": "PERF-1", "preco_centavos": 5000},
    )
    assert resp.status_code == 409


def test_promocao_vigente_altera_preco(client, staff_headers, produto_com_variante):
    agora = datetime.now(timezone.utc)
    resp = client.post(
        f"/api/admin/produtos/{produto_com_variante['id']}/variantes",
        headers=staff_headers,
        json={
            "sku": "PERF-PROMO",
            "preco_centavos": 20000,
            "preco_promocional_centavos": 15000,
            "promocao_inicio": (agora - timedelta(days=1)).isoformat(),
            "promocao_fim": (agora + timedelta(days=1)).isoformat(),
        },
    )
    body = resp.json()
    assert body["em_promocao"] is True
    assert body["preco_vigente_centavos"] == 15000


def test_promocao_expirada_usa_preco_normal(client, staff_headers, produto_com_variante):
    agora = datetime.now(timezone.utc)
    resp = client.post(
        f"/api/admin/produtos/{produto_com_variante['id']}/variantes",
        headers=staff_headers,
        json={
            "sku": "PERF-EXP",
            "preco_centavos": 20000,
            "preco_promocional_centavos": 15000,
            "promocao_inicio": (agora - timedelta(days=10)).isoformat(),
            "promocao_fim": (agora - timedelta(days=1)).isoformat(),
        },
    )
    body = resp.json()
    assert body["em_promocao"] is False
    assert body["preco_vigente_centavos"] == 20000


def test_promo_maior_que_preco_rejeitada(client, staff_headers, produto_com_variante):
    resp = client.post(
        f"/api/admin/produtos/{produto_com_variante['id']}/variantes",
        headers=staff_headers,
        json={"sku": "PERF-INV", "preco_centavos": 100, "preco_promocional_centavos": 200},
    )
    assert resp.status_code == 422


def test_vitrine_lista_apenas_ativos_com_menor_preco(client, staff_headers, db_session, categoria):
    marca = Brand(nome="Malta Gold", slug="malta-gold")
    db_session.add(marca)
    db_session.commit()

    prod = client.post(
        "/api/admin/produtos",
        headers=staff_headers,
        json={
            "nome": "Visível",
            "slug": "visivel",
            "categoria_id": categoria.id,
            "marca_id": marca.id,
        },
    ).json()
    for sku, preco in [("V-1", 8000), ("V-2", 5000)]:
        client.post(
            f"/api/admin/produtos/{prod['id']}/variantes",
            headers=staff_headers,
            json={"sku": sku, "preco_centavos": preco},
        )
    client.post(
        "/api/admin/produtos",
        headers=staff_headers,
        json={"nome": "Oculto", "slug": "oculto", "categoria_id": categoria.id, "ativo": False},
    )

    resp = client.get("/api/produtos")
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "visivel"
    assert body["items"][0]["preco_vigente_centavos"] == 5000

    filtrado = client.get("/api/produtos", params={"categoria": "perfumes", "marca": "malta-gold"})
    assert filtrado.json()["total"] == 1

    vazio = client.get("/api/produtos", params={"q": "inexistente"})
    assert vazio.json()["total"] == 0


def test_detalhe_produto_inativo_retorna_404(client, staff_headers, categoria):
    client.post(
        "/api/admin/produtos",
        headers=staff_headers,
        json={"nome": "Inativo", "slug": "inativo", "categoria_id": categoria.id, "ativo": False},
    )
    assert client.get("/api/produtos/inativo").status_code == 404
