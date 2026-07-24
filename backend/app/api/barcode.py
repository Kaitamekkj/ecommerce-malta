from fastapi import APIRouter, Depends

from app.dependencies.auth import require_roles
from app.dependencies.barcode import get_barcode_provider
from app.integrations.barcode.base import BarcodeProvider
from app.models.user import UserTipo
from app.schemas.barcode import BarcodeLookupOut

router = APIRouter(prefix="/admin/codigo-barras", tags=["codigo-barras"])

staff = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))


@router.get("/{codigo}", response_model=BarcodeLookupOut, dependencies=[staff])
def lookup(codigo: str, provider: BarcodeProvider = Depends(get_barcode_provider)):
    info = provider.lookup(codigo.strip())
    return BarcodeLookupOut(
        codigo_barras=codigo.strip(),
        encontrado=info.encontrado,
        nome=info.nome,
        marca=info.marca,
        imagem=info.imagem,
    )
