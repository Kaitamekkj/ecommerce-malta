import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant
from app.models.customer import Coupon  # noqa: F401  garante metadata carregada
from app.models.stock import OrigemEstoque, StockItem
from app.models.user import User, UserTipo


@pytest.fixture()
def staff_headers(client, db_session):
    user = User(
        nome="Estoquista",
        email="estoque@malta.store",
        senha_hash=hash_password("estoque123"),
        tipo=UserTipo.FUNCIONARIO,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": user.email, "senha": "estoque123"})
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
    db_session.commit()
    return v


def _item(client, headers, variante_id, minimo=0, origem="fisico", fornecedor_id=None):
    body = {"variante_id": variante_id, "origem": origem, "estoque_minimo": minimo}
    if fornecedor_id:
        body["fornecedor_id"] = fornecedor_id
    return client.post("/api/admin/estoque/itens", headers=headers, json=body).json()


def test_criar_item_e_entrada(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id, minimo=5)
    assert item["quantidade"] == 0
    assert item["abaixo_do_minimo"] is True

    resp = client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada",
        headers=staff_headers,
        json={"quantidade": 20, "motivo": "Compra inicial"},
    )
    body = resp.json()
    assert body["quantidade"] == 20
    assert body["disponivel"] == 20
    assert body["abaixo_do_minimo"] is False


def test_saida_respeita_disponivel(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 10}
    )
    ok = client.post(
        f"/api/admin/estoque/itens/{item['id']}/saida", headers=staff_headers, json={"quantidade": 4}
    )
    assert ok.json()["quantidade"] == 6

    demais = client.post(
        f"/api/admin/estoque/itens/{item['id']}/saida", headers=staff_headers, json={"quantidade": 99}
    )
    assert demais.status_code == 400


def test_reserva_e_liberacao(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 10}
    )
    reservado = client.post(
        f"/api/admin/estoque/itens/{item['id']}/reservar", headers=staff_headers, json={"quantidade": 3}
    ).json()
    assert reservado["reservado"] == 3
    assert reservado["disponivel"] == 7

    # não pode dar saída além do disponível quando há reserva
    bloqueado = client.post(
        f"/api/admin/estoque/itens/{item['id']}/saida", headers=staff_headers, json={"quantidade": 8}
    )
    assert bloqueado.status_code == 400

    liberado = client.post(
        f"/api/admin/estoque/itens/{item['id']}/liberar", headers=staff_headers, json={"quantidade": 3}
    ).json()
    assert liberado["reservado"] == 0
    assert liberado["disponivel"] == 10


def test_liberar_alem_do_reservado_falha(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    resp = client.post(
        f"/api/admin/estoque/itens/{item['id']}/liberar", headers=staff_headers, json={"quantidade": 1}
    )
    assert resp.status_code == 400


def test_inventario_define_quantidade_absoluta(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 50}
    )
    ajustado = client.post(
        f"/api/admin/estoque/itens/{item['id']}/inventario",
        headers=staff_headers,
        json={"quantidade": 42, "motivo": "Contagem física"},
    ).json()
    assert ajustado["quantidade"] == 42


def test_inventario_menor_que_reservado_falha(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 10}
    )
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/reservar", headers=staff_headers, json={"quantidade": 6}
    )
    resp = client.post(
        f"/api/admin/estoque/itens/{item['id']}/inventario", headers=staff_headers, json={"quantidade": 3}
    )
    assert resp.status_code == 400


def test_historico_registra_movimentos(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 10}
    )
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/saida", headers=staff_headers, json={"quantidade": 4}
    )
    hist = client.get(
        f"/api/admin/estoque/itens/{item['id']}/historico", headers=staff_headers
    ).json()
    assert len(hist) == 2
    # mais recente primeiro
    assert hist[0]["tipo"] == "saida"
    assert hist[0]["quantidade_resultante"] == 6


def test_disponibilidade_soma_origens_fisico_e_dropship(client, staff_headers, db_session, variante):
    from app.models.catalog import Supplier

    fornecedor = Supplier(nome="Aurum", email="a@a.com")
    db_session.add(fornecedor)
    db_session.commit()

    fisico = _item(client, staff_headers, variante.id, origem="fisico")
    drop = _item(
        client, staff_headers, variante.id, origem="dropshipping", fornecedor_id=fornecedor.id
    )
    client.post(
        f"/api/admin/estoque/itens/{fisico['id']}/entrada", headers=staff_headers, json={"quantidade": 8}
    )
    client.post(
        f"/api/admin/estoque/itens/{drop['id']}/entrada", headers=staff_headers, json={"quantidade": 15}
    )

    disp = client.get(f"/api/variantes/{variante.id}/disponibilidade").json()
    assert disp["disponivel"] == 23
    assert disp["por_origem"]["fisico"] == 8
    assert disp["por_origem"]["dropshipping"] == 15


def test_dropship_exige_fornecedor(client, staff_headers, variante):
    resp = client.post(
        "/api/admin/estoque/itens",
        headers=staff_headers,
        json={"variante_id": variante.id, "origem": "dropshipping"},
    )
    assert resp.status_code == 400


def test_alerta_estoque_minimo(client, staff_headers, variante):
    item = _item(client, staff_headers, variante.id, minimo=5)
    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 4}
    )
    alertas = client.get("/api/admin/estoque/alertas", headers=staff_headers).json()
    assert any(a["id"] == item["id"] for a in alertas)

    client.post(
        f"/api/admin/estoque/itens/{item['id']}/entrada", headers=staff_headers, json={"quantidade": 10}
    )
    alertas2 = client.get("/api/admin/estoque/alertas", headers=staff_headers).json()
    assert all(a["id"] != item["id"] for a in alertas2)


def test_estoque_exige_staff(client, variante):
    reg = client.post(
        "/api/auth/register",
        json={"nome": "Cliente", "email": "c@malta.store", "senha": "senha12345"},
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    resp = client.post(
        "/api/admin/estoque/itens",
        headers=headers,
        json={"variante_id": variante.id, "origem": "fisico"},
    )
    assert resp.status_code == 403


def test_criar_item_duplicado_falha(client, staff_headers, variante):
    _item(client, staff_headers, variante.id)
    resp = client.post(
        "/api/admin/estoque/itens",
        headers=staff_headers,
        json={"variante_id": variante.id, "origem": "fisico"},
    )
    assert resp.status_code == 409
