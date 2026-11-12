"""Análisis avanzado de clientes y ventas."""

from .client import Client
from .client_collection import ClientCollection, ClientNotFoundError
from .sale import Sale
from .sales_collection import SalesCollection

__all__ = ["Client", "ClientCollection", "ClientNotFoundError", "Sale", "SalesCollection"]
