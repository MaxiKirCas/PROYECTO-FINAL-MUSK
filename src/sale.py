"""Modelo de dominio para una venta."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Mapping


@dataclass(frozen=True)
class Sale:
    """Venta individual leída del fichero CSV."""

    sale_id: str
    client_id: int
    product: str
    category: str
    amount: float
    date: date

    def __post_init__(self) -> None:
        if not str(self.sale_id).strip():
            raise ValueError("sale_id no puede estar vacío.")
        object.__setattr__(self, "sale_id", str(self.sale_id).strip())
        if isinstance(self.client_id, bool) or not isinstance(self.client_id, int):
            raise TypeError(f"client_id debe ser un entero, no {type(self.client_id).__name__}.")
        if not isinstance(self.product, str) or not self.product.strip():
            raise ValueError("El producto no puede estar vacío.")
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("La categoría no puede estar vacía.")
        object.__setattr__(self, "amount", _to_amount(self.amount))
        object.__setattr__(self, "date", _to_date(self.date))

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> Sale:
        """Crea una venta a partir de una fila del CSV de entrada."""
        return cls(
            sale_id=str(record["sale_id"]),
            client_id=int(record["client_id"]),
            product=str(record["product"]).strip(),
            category=str(record["category"]).strip(),
            amount=record["amount"],
            date=record["date"],
        )

    def to_dict(self) -> dict[str, Any]:
        """Devuelve la venta como diccionario serializable a JSON."""
        return {
            "sale_id": self.sale_id,
            "client_id": self.client_id,
            "product": self.product,
            "category": self.category,
            "amount": self.amount,
            "date": self.date.isoformat(),
        }


def _to_amount(value: Any) -> float:
    if isinstance(value, bool):
        raise TypeError("El importe no puede ser un booleano.")
    amount = float(value)
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(f"Importe no válido: {value!r}.")
    return amount


def _to_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value.strip())
    raise TypeError(f"Fecha no válida: {value!r}.")
