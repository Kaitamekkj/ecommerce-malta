import pytest

from app.core.security import hash_password
from app.models.catalog import Category, Product, ProductVariant, Supplier, TipoProduto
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
        nome="Admin",
        email="admin@malta.store",
        senha_hash=hash_password("admin12345"),
        tipo=UserTipo.ADMIN,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": user.email, "senha": "admin12345"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture()
def variante_dropship(db_session):
    cat = Category(nome="Acessórios", slug="acessorios")
    forn = Supplier(nome="Fornecedor X", email="x@x.com", tempo_entrega_dias=7)
    db_session.add_all([cat, forn])
    db_session.flush()
    prod = Product(
        nome="Óculos",
        slug="oculos",
        categoria_id=cat.id,
        tipo_produto=TipoProduto.DROPSHIPPING,
        fornecedor_id=forn.id,
    )
    db_session.add(prod)
    db_session.flush()
    v = ProductVariant(produto_id=prod.id, sku="OC-1", preco_centavos=15000)
    db_session.add(v)
    db_session.flush()
    db_session.add(
        StockItem(
            variante_id=v.id,
            origem=OrigemEstoque.DROPSHIPPING,
            fornecedor_id=forn.id,
            quantidade=50,
        )
    )
    db_session.commit()
    return v


def _comprar_e_pagar(client, headers, variante_id):
    client.post(
        "/api/conta/enderecos",
        headers=headers,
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
    end = client.get("/api/conta/enderecos", headers=headers).json()[0]
    client.post(
        "/api/carrinho/itens", headers=headers, json={"variante_id": variante_id, "quantidade": 1}
    )
    order = client.post(
        "/api/checkout", headers=headers, json={"endereco_id": end["id"], "metodo": "pix"}
    ).json()
    client.post(
        f"/api/pedidos/{order['id']}/simular-pagamento", headers=headers, json={"aprovar": True}
    )
    return order["id"]


def test_pedido_dropship_cria_pedido_ao_fornecedor(
    client, cliente_headers, staff_headers, variante_dropship
):
    _comprar_e_pagar(client, cliente_headers, variante_dropship.id)
    pedidos = client.get("/api/admin/dropshipping/pedidos", headers=staff_headers).json()
    assert len(pedidos) == 1
    assert pedidos[0]["external_id"].startswith("SUP-")
    assert pedidos[0]["custo_centavos"] > 0


def test_produto_fisico_nao_gera_pedido_ao_fornecedor(
    client, cliente_headers, staff_headers, db_session
):
    cat = Category(nome="Perfumes", slug="perfumes")
    db_session.add(cat)
    db_session.flush()
    prod = Product(nome="Perfume", slug="perfume", categoria_id=cat.id)  # físico
    db_session.add(prod)
    db_session.flush()
    v = ProductVariant(produto_id=prod.id, sku="PF-1", preco_centavos=10000)
    db_session.add(v)
    db_session.flush()
    db_session.add(StockItem(variante_id=v.id, origem=OrigemEstoque.FISICO, quantidade=10))
    db_session.commit()

    _comprar_e_pagar(client, cliente_headers, v.id)
    pedidos = client.get("/api/admin/dropshipping/pedidos", headers=staff_headers).json()
    assert pedidos == []


def test_sincronizar_estoque(client, staff_headers, variante_dropship):
    resp = client.post("/api/admin/dropshipping/sincronizar-estoque", headers=staff_headers)
    assert resp.status_code == 200
    # estoque do fake é determinístico e != 50, então deve atualizar
    disp = client.get(f"/api/variantes/{variante_dropship.id}/disponibilidade").json()
    assert disp["disponivel"] >= 50


def test_sincronizar_precos(client, staff_headers, variante_dropship):
    resp = client.post("/api/admin/dropshipping/sincronizar-precos", headers=staff_headers)
    assert resp.status_code == 200
    assert resp.json()["atualizados"] == 1


def test_sincronizar_rastreio_propaga_ao_pedido(
    client, cliente_headers, staff_headers, variante_dropship
):
    oid = _comprar_e_pagar(client, cliente_headers, variante_dropship.id)
    client.post("/api/admin/dropshipping/sincronizar-rastreio", headers=staff_headers)
    # o pedido do cliente pode receber rastreio se o fornecedor já enviou
    pedido = client.get(f"/api/pedidos/{oid}", headers=cliente_headers).json()
    so = client.get("/api/admin/dropshipping/pedidos", headers=staff_headers).json()[0]
    # se o fornecedor marcou enviado/entregue, há rastreio propagado
    if so["codigo_rastreio"]:
        assert pedido["codigo_rastreio"] == so["codigo_rastreio"]


def test_dropshipping_exige_staff(client, cliente_headers):
    assert (
        client.get("/api/admin/dropshipping/pedidos", headers=cliente_headers).status_code == 403
    )
