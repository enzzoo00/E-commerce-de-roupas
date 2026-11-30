"""Formato dos dados que entram e saem da API (JSON em camelCase, como no serviço de Clientes)."""
from decimal import Decimal
from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Base(BaseModel):
    # Aceita e devolve camelCase (produtoId) e recusa campos desconhecidos
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class NovoItem(Base):
    produto_id: int = Field(gt=0)
    nome: Annotated[Texto, StringConstraints(max_length=120)]
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    tamanho: Annotated[Texto, StringConstraints(max_length=10, to_upper=True)]
    cor: Annotated[Texto, StringConstraints(max_length=30)]
    quantidade: int = Field(default=1, ge=1, le=99)
    imagem_url: Optional[Annotated[str, StringConstraints(max_length=500)]] = None


class AlterarQuantidade(Base):
    quantidade: int = Field(ge=1, le=99)


class Item(Base):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    id: int
    produto_id: int
    nome: str
    preco: float
    tamanho: str
    cor: str
    quantidade: int
    imagem_url: Optional[str] = None
    subtotal: float


class Carrinho(Base):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    cliente_id: int
    itens: list[Item]
    quantidade_itens: int
    total: float
