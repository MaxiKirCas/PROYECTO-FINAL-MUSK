"""Colección de clientes con consultas por identificador y país."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd

from .client import Client


class ClientNotFoundError(KeyError):
    """No existe ningún cliente con el identificador pedido."""


class ClientCollection:
    """Contiene una lista de clientes con identificador único."""

    def __init__(self, clients: Iterable[Client]) -> None:
        self._clients: tuple[Client, ...] = tuple(clients)
        self._by_id: dict[int, Client] = {}
        for client in self._clients:
            if client.client_id in self._by_id:
                raise ValueError(f"client_id duplicado: {client.client_id}.")
            self._by_id[client.client_id] = client

    @classmethod
    def from_json(cls, path: Path | str) -> ClientCollection:
        """Carga los clientes desde un fichero JSON con una lista de objetos."""
        with open(path, "r", encoding="utf-8") as fichero:
            records = json.load(fichero)
        if not isinstance(records, list):
            raise ValueError(f"{path} debe contener una lista de clientes.")
        return cls(Client.from_dict(record) for record in records)

    def __len__(self) -> int:
        return len(self._clients)

    def __iter__(self) -> Iterator[Client]:
        return iter(self._clients)

    def __contains__(self, client_id: object) -> bool:
        return client_id in self._by_id

    def get_client_by_id(self, client_id: int) -> Client:
        """Devuelve el cliente con ese identificador."""
        try:
            return self._by_id[client_id]
        except KeyError:
            raise ClientNotFoundError(client_id) from None

    def clients_by_country(self, country: str) -> list[Client]:
        """Devuelve los clientes de un país."""
        return [client for client in self._clients if client.country == country]

    def countries(self) -> list[str]:
        """Países presentes, en orden de primera aparición."""
        return list(dict.fromkeys(client.country for client in self._clients))

    def to_dataframe(self) -> pd.DataFrame:
        """Devuelve los clientes como DataFrame de pandas."""
        columns = ["client_id", "name", "country", "signup_date"]
        return pd.DataFrame([client.to_dict() for client in self._clients], columns=columns)
