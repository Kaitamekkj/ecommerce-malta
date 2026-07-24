import httpx

from app.integrations.barcode.base import BarcodeInfo, BarcodeProvider

# Open Beauty Facts (cosméticos) primeiro, Open Food Facts como fallback.
# APIs públicas e gratuitas, sem chave. https://openbeautyfacts.org
_BASES = [
    "https://world.openbeautyfacts.org",
    "https://world.openfoodfacts.org",
]
_HEADERS = {"User-Agent": "MaltaEcommerce/0.1 (contato@malta.store)"}


class OpenFactsProvider(BarcodeProvider):
    def __init__(self, timeout: float = 8.0):
        self.timeout = timeout

    def lookup(self, codigo_barras: str) -> BarcodeInfo:
        for base in _BASES:
            info = self._consultar(base, codigo_barras)
            if info.encontrado:
                return info
        return BarcodeInfo(encontrado=False)

    def _consultar(self, base: str, codigo: str) -> BarcodeInfo:
        url = f"{base}/api/v0/product/{codigo}.json"
        try:
            resp = httpx.get(url, timeout=self.timeout, headers=_HEADERS)
            resp.raise_for_status()
            data = resp.json()
        except (httpx.HTTPError, ValueError):
            return BarcodeInfo(encontrado=False)

        if data.get("status") != 1:
            return BarcodeInfo(encontrado=False)

        produto = data.get("product", {})
        nome = (produto.get("product_name") or "").strip() or None
        marca = (produto.get("brands") or "").split(",")[0].strip() or None
        imagem = produto.get("image_url") or produto.get("image_front_url") or None
        if not nome:
            return BarcodeInfo(encontrado=False)
        return BarcodeInfo(encontrado=True, nome=nome, marca=marca, imagem=imagem)
