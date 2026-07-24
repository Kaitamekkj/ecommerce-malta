import hashlib

from app.integrations.barcode.base import BarcodeInfo, BarcodeProvider

_MARCAS = ["Malta Gold", "Áurea", "L'Essence", "Noir", "Aurum"]
_TIPOS = ["Perfume", "Batom", "Máscara", "Sérum", "Paleta"]


class FakeBarcodeProvider(BarcodeProvider):
    """Retorna dados determinísticos por código. Códigos terminados em 0
    simulam 'não encontrado' para testar o caminho de preenchimento manual."""

    def lookup(self, codigo_barras: str) -> BarcodeInfo:
        if not codigo_barras or codigo_barras.endswith("0"):
            return BarcodeInfo(encontrado=False)
        h = int(hashlib.sha256(codigo_barras.encode()).hexdigest(), 16)
        tipo = _TIPOS[h % len(_TIPOS)]
        marca = _MARCAS[(h // 7) % len(_MARCAS)]
        return BarcodeInfo(
            encontrado=True,
            nome=f"{tipo} {marca} {codigo_barras[-4:]}",
            marca=marca,
            imagem=None,
        )
