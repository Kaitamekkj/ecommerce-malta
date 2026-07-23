CLIENTE = {"nome": "Cliente Teste", "email": "cliente@malta.store", "senha": "senha12345"}


def register(client, **overrides):
    return client.post("/api/auth/register", json={**CLIENTE, **overrides})


def test_register_cria_cliente_e_retorna_tokens(client):
    resp = register(client)
    assert resp.status_code == 201
    body = resp.json()
    assert body["access_token"] and body["refresh_token"]
    assert body["user"]["tipo"] == "cliente"
    assert "senha" not in body["user"] and "senha_hash" not in body["user"]


def test_register_email_duplicado_retorna_409(client):
    register(client)
    assert register(client).status_code == 409


def test_login_com_senha_errada_retorna_401(client):
    register(client)
    resp = client.post("/api/auth/login", json={"email": CLIENTE["email"], "senha": "errada123"})
    assert resp.status_code == 401


def test_me_retorna_usuario_autenticado(client):
    access = register(client).json()["access_token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == CLIENTE["email"]


def test_me_sem_token_retorna_401(client):
    assert client.get("/api/auth/me").status_code == 401


def test_refresh_rotaciona_e_revoga_token_usado(client):
    refresh = register(client).json()["refresh_token"]

    first = client.post("/api/auth/refresh", json={"refresh_token": refresh})
    assert first.status_code == 200
    assert first.json()["refresh_token"] != refresh

    reused = client.post("/api/auth/refresh", json={"refresh_token": refresh})
    assert reused.status_code == 401


def test_logout_revoga_refresh_token(client):
    refresh = register(client).json()["refresh_token"]
    assert client.post("/api/auth/logout", json={"refresh_token": refresh}).status_code == 204
    assert client.post("/api/auth/refresh", json={"refresh_token": refresh}).status_code == 401


def test_usuarios_negado_para_cliente(client):
    access = register(client).json()["access_token"]
    resp = client.get("/api/auth/usuarios", headers={"Authorization": f"Bearer {access}"})
    assert resp.status_code == 403


def test_usuarios_permitido_para_admin(client, admin_user):
    login = client.post(
        "/api/auth/login", json={"email": admin_user.email, "senha": "admin12345"}
    )
    access = login.json()["access_token"]
    resp = client.get("/api/auth/usuarios", headers={"Authorization": f"Bearer {access}"})
    assert resp.status_code == 200
    assert any(u["tipo"] == "admin" for u in resp.json())
