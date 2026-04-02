from pydantic import BaseModel, Field
from typing import Optional


class ClienteCreate(BaseModel):
    nome: str = Field(..., min_length=2)
    telefone: Optional[str] = None
    ultima_compra: Optional[str] = None


class ProdutoCreate(BaseModel):
    nome: str = Field(..., min_length=2)
    quantidade: int = Field(..., ge=0)
    preco: float = Field(..., ge=0)


class VendaCreate(BaseModel):
    cliente_id: int
    produto_id: int
    quantidade: int = Field(..., ge=1)
