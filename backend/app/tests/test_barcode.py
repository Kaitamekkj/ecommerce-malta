import pytest

from app.core.security import hash_password
from app.dependencies.barcode import get_barcode_provider
from app.integrations.barcode.fake import FakeBarcodeProvider
from app.models.user import User, UserTipo
from main import app


@pytest.fixture(autouse=True)
def _fake_provider():
    app.dependency_overrides[get_barcode_provider] = lambda: FakeBarcodeProvider()
    yield
    app.dependency_overrides.pop(get_barcode_provider, None)


@pytest.fixture()
def staff_headers(client, db_session):
    user = User(
        nome="Admin",
        email="admin@malta.store",
        senha_hash=hash_password("admin12345"),
        tipo=UserTipo.ADMIN,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": user.email, "senha": "admin12345"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_lookup_encontrado(client, staff_headers):
    resp = client.get("/api/admin/codigo-barras/7891234567891", headers=staff_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["encontrado"] is True
    assert body["nome"]
    assert body["marca"]
    assert body["codigo_barras"] == "7891234567891"


def test_lookup_nao_encontrado(client, staff_headers):
    # código terminado em 0 -> fake retorna não encontrado
    resp = client.get("/api/admin/codigo-barras/7891234567890", headers=staff_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["encontrado"] is False
    assert body["nome"] is None


def test_lookup_exige_staff(client):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "c@malta.store", "senha": "senha12345"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    assert client.get("/api/admin/codigo-barras/7891234567891", headers=headers).status_code == 403


def test_lookup_exige_autenticacao(client):
    assert client.get("/api/admin/codigo-barras/7891234567891").status_code == 401
