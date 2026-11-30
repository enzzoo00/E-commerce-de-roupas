"""Formato dos dados que entram e saem da API (JSON em camelCase)."""
from datetime import datetime
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from pydantic.alias_generators import to_camel

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class Base(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Cartao(Base):
    """Dados do cartão: repassados ao serviço de Pagamento e NUNCA gravados no banco."""

    model_config = ConfigDict(extra="forbid")

    nome_titular: Texto
    numero_cartao: Texto = Field(repr=False)
    validade: Texto
    cvv: Texto = Field(repr=False)


class NovoPedido(Base):
    model_config = ConfigDict(extra="forbid")

    endereco_id: Optional[int] = None
    metodo_pagamento: Literal["PIX", "CARTAO"]
    cartao: Optional[Cartao] = None

    @model_validator(mode="after")
    def cartao_obrigatorio(self):
        if self.metodo_pagamento == "CARTAO" and self.cartao is None:
            raise ValueError("Informe os dados do cartão.")
        if self.metodo_pagamento == "PIX":
            self.cartao = None
        return self


class ItemPedido(Base):
    id: int
    produto_id: int
    nome: str
    tamanho: str
    cor: str
    quantidade: int
    preco_unitario: float
    subtotal: float


class Pedido(Base):
    id: int
    cliente_id: int
    status: str
    metodo_pagamento: str
    total: float
    pagamento_id: Optional[str] = None
    endereco_entrega: Optional[str] = None
    criado_em: datetime
    itens: list[ItemPedido]
