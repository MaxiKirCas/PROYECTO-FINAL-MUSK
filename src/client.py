"""Modelo de dominio para un cliente."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Mapping


@dataclass(frozen=True)
class Client:
    """Cliente individual leído del fichero JSON."""

    client_id: int
    name: str
    country: str
    signup_date: date

    def __post_init__(self) -> None:
        if isinstance(self.client_id, bool) or not isinstance(self.client_id, int):
            raise TypeError(f"client_id debe ser un entero, no {type(self.client_id).__name__}.")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("El nombre del cliente no puede estar vacío.")
        if not isinstance(self.country, str) or not self.country.strip():
            raise ValueError("El país del cliente no puede estar vacío.")
        object.__setattr__(self, "signup_date", _to_date(self.signup_date))

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Client:
        """Crea un cliente a partir de un registro del JSON de entrada."""
        return cls(
            client_id=int(data["client_id"]),
            name=str(data["name"]),
            country=str(data["country"]),
            signup_date=data["signup_date"],
        )

    def to_dict(self) -> dict[str, Any]:
        """Devuelve el cliente como diccionario serializable a JSON."""
        return {
            "client_id": self.client_id,
            "name": self.name,
            "country": self.country,
            "signup_date": self.signup_date.isoformat(),
        }


def _to_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value.strip())
    raise TypeError(f"Fecha no válida: {value!r}.")
