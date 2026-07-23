from datetime import datetime, timedelta, timezone

import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant
from app.models.user import User, UserTipo

ENDERECO = {
    "apelido": "Casa",
    "cep": "01310100",
    "logradouro": "Av. Paulista",
    "numero": "1000",
    "bairro": "Bela Vista",
    "cidade": "São Paulo",
    "uf": "SP",
}


@pytest.fixture()
def cliente_headers(client):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "cli@malta.store", "senha": "senha12345"},
    )
    return {"Authorization": f"Bearer {reg.json()['access_token']}"}


@pytest.fixture()
def outro_cliente_headers(client):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Outro", "email": "outro@malta.store", "senha": "senha12345"},
    )
    return {"Authorization": f"Bearer {reg.json()['access_token']}"}


@pytest.fixture()
def admin_headers(client, admin_user):
    login = client.post(
        "/api/auth/login", json={"email": admin_user.email, "senha": "admin12345"}
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture()
def produto(db_session):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    prod = Product(nome="Perfume", slug="perfume", categoria_id=cat.id)
    db_session.add(prod)
    db_session.flush()
    db_session.add(ProductVariant(produto_id=prod.id, sku="P-1", preco_centavos=10000))
    db_session.commit()
    return prod


# ---------- perfil ----------

def test_atualizar_perfil(client, cliente_headers):
    resp = client.put(
        "/api/conta/perfil",
        headers=cliente_headers,
        json={"nome": "Novo Nome", "telefone": "11999990000"},
    )
    assert resp.status_code == 200
    assert resp.json()["nome"] == "Novo Nome"


def test_trocar_senha_exige_senha_atual_correta(client, cliente_headers):
    errado = client.put(
        "/api/conta/senha",
        headers=cliente_headers,
        json={"senha_atual": "errada999", "senha_nova": "novasenha123"},
    )
    assert errado.status_code == 400

    certo = client.put(
        "/api/conta/senha",
        headers=cliente_headers,
        json={"senha_atual": "senha12345", "senha_nova": "novasenha123"},
    )
    assert certo.status_code == 204

    login = client.post(
        "/api/auth/login", json={"email": "cli@malta.store", "senha": "novasenha123"}
    )
    assert login.status_code == 200


# ---------- endereços ----------

def test_primeiro_endereco_vira_padrao(client, cliente_headers):
    resp = client.post("/api/conta/enderecos", headers=cliente_headers, json=ENDERECO)
    assert resp.status_code == 201
    assert resp.json()["padrao"] is True


def test_novo_padrao_desmarca_anterior(client, cliente_headers):
    client.post("/api/conta/enderecos", headers=cliente_headers, json=ENDERECO)
    client.post(
        "/api/conta/enderecos",
        headers=cliente_headers,
        json={**ENDERECO, "apelido": "Trabalho", "padrao": True},
    )
    lista = client.get("/api/conta/enderecos", headers=cliente_headers).json()
    padroes = [e for e in lista if e["padrao"]]
    assert len(lista) == 2
    assert len(padroes) == 1
    assert padroes[0]["apelido"] == "Trabalho"


def test_nao_acessa_endereco_de_outro_usuario(client, cliente_headers, outro_cliente_headers):
    created = client.post("/api/conta/enderecos", headers=cliente_headers, json=ENDERECO).json()
    resp = client.put(
        f"/api/conta/enderecos/{created['id']}",
        headers=outro_cliente_headers,
        json={**ENDERECO, "apelido": "Invadido"},
    )
    assert resp.status_code == 404
    resp = client.delete(
        f"/api/conta/enderecos/{created['id']}", headers=outro_cliente_headers
    )
    assert resp.status_code == 404


def test_cep_invalido_rejeitado(client, cliente_headers):
    resp = client.post(
        "/api/conta/enderecos", headers=cliente_headers, json={**ENDERECO, "cep": "abc"}
    )
    assert resp.status_code == 422


# ---------- favoritos ----------

def test_toggle_favorito(client, cliente_headers, produto):
    add = client.post(
        "/api/conta/favoritos", headers=cliente_headers, json={"produto_id": produto.id}
    )
    assert add.json()["favoritado"] is True

    lista = client.get("/api/conta/favoritos", headers=cliente_headers).json()
    assert len(lista) == 1
    assert lista[0]["produto"]["slug"] == "perfume"

    remove = client.post(
        "/api/conta/favoritos", headers=cliente_headers, json={"produto_id": produto.id}
    )
    assert remove.json()["favoritado"] is False
    assert client.get("/api/conta/favoritos", headers=cliente_headers).json() == []


def test_favoritar_produto_inexistente_404(client, cliente_headers):
    resp = client.post(
        "/api/conta/favoritos", headers=cliente_headers, json={"produto_id": 9999}
    )
    assert resp.status_code == 404


# ---------- cashback ----------

def test_cashback_saldo_e_extrato(client, cliente_headers, admin_headers):
    me = client.get("/api/auth/me", headers=cliente_headers).json()
    client.post(
        "/api/admin/cashback",
        headers=admin_headers,
        json={"user_id": me["id"], "valor_centavos": 1500, "descricao": "Bônus de boas-vindas"},
    )
    client.post(
        "/api/admin/cashback",
        headers=admin_headers,
        json={"user_id": me["id"], "valor_centavos": -500, "descricao": "Uso em pedido"},
    )
    resumo = client.get("/api/conta/cashback", headers=cliente_headers).json()
    assert resumo["saldo_centavos"] == 1000
    assert len(resumo["lancamentos"]) == 2


def test_debito_maior_que_saldo_rejeitado(client, cliente_headers, admin_headers):
    me = client.get("/api/auth/me", headers=cliente_headers).json()
    resp = client.post(
        "/api/admin/cashback",
        headers=admin_headers,
        json={"user_id": me["id"], "valor_centavos": -100, "descricao": "Débito indevido"},
    )
    assert resp.status_code == 400


def test_cashback_admin_exige_admin(client, cliente_headers):
    resp = client.post(
        "/api/admin/cashback",
        headers=cliente_headers,
        json={"user_id": 1, "valor_centavos": 100, "descricao": "Tentativa"},
    )
    assert resp.status_code == 403


# ---------- cupons ----------

def test_cupom_valido_e_expirado(client, cliente_headers, admin_headers):
    agora = datetime.now(timezone.utc)
    client.post(
        "/api/admin/cupons",
        headers=admin_headers,
        json={"codigo": "BEMVINDO10", "tipo": "percentual", "valor": 1000},
    )
    client.post(
        "/api/admin/cupons",
        headers=admin_headers,
        json={
            "codigo": "EXPIRADO",
            "tipo": "fixo",
            "valor": 500,
            "validade_fim": (agora - timedelta(days=1)).isoformat(),
        },
    )

    ok = client.get(
        "/api/cupons/validar", headers=cliente_headers, params={"codigo": "bemvindo10"}
    ).json()
    assert ok["valido"] is True
    assert ok["tipo"] == "percentual"
    assert ok["valor"] == 1000

    expirado = client.get(
        "/api/cupons/validar", headers=cliente_headers, params={"codigo": "EXPIRADO"}
    ).json()
    assert expirado["valido"] is False

    inexistente = client.get(
        "/api/cupons/validar", headers=cliente_headers, params={"codigo": "NADA"}
    ).json()
    assert inexistente["valido"] is False


def test_cupom_percentual_acima_de_100_rejeitado(client, admin_headers):
    resp = client.post(
        "/api/admin/cupons",
        headers=admin_headers,
        json={"codigo": "ABSURDO", "tipo": "percentual", "valor": 20000},
    )
    assert resp.status_code == 422


def test_criar_cupom_exige_staff(client, cliente_headers):
    resp = client.post(
        "/api/admin/cupons",
        headers=cliente_headers,
        json={"codigo": "HACK", "tipo": "fixo", "valor": 100},
    )
    assert resp.status_code == 403
