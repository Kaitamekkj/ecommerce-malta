from app.core.config import settings
from app.integrations.barcode.base import BarcodeProvider
from app.integrations.barcode.fake import FakeBarcodeProvider
from app.integrations.barcode.openfacts import OpenFactsProvider


def get_barcode_provider() -> BarcodeProvider:
    if settings.barcode_provider == "fake":
        return FakeBarcodeProvider()
    return OpenFactsProvider()
