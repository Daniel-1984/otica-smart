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


class OrdemCreate(BaseModel):
    cliente_id: Optional[int] = None
    descricao: str = Field(..., min_length=2)
    status: str = 'aberto'
    valor: float = Field(0, ge=0)


class ReceitaCreate(BaseModel):
    cliente_id: Optional[int] = None
    od_esf: Optional[float] = None
    od_cil: Optional[float] = None
    od_eixo: Optional[int] = None
    oe_esf: Optional[float] = None
    oe_cil: Optional[float] = None
    oe_eixo: Optional[int] = None
    adicao: Optional[float] = None
    dnp: Optional[str] = None
    observacao: Optional[str] = None
    data: Optional[str] = None


class CaixaCreate(BaseModel):
    tipo: str  # 'entrada' | 'saida'
    descricao: str = Field(..., min_length=2)
    valor: float = Field(..., gt=0)
    categoria: Optional[str] = None
    data: Optional[str] = None


class FornecedorCreate(BaseModel):
    nome: str = Field(..., min_length=2)
    telefone: Optional[str] = None
    email: Optional[str] = None
    cnpj: Optional[str] = None


class AgendamentoCreate(BaseModel):
    cliente_id: Optional[int] = None
    data_hora: str
    descricao: Optional[str] = None
    status: str = 'agendado'


class UsuarioCreate(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=4)
    role: str = 'vendedor'
