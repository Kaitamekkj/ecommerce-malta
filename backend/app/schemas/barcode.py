from pydantic import BaseModel


class BarcodeLookupOut(BaseModel):
    codigo_barras: str
    encontrado: bool
    nome: str | None = None
    marca: str | None = None
    imagem: str | None = None
