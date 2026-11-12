"""Colección de ventas con consultas por cliente y por categoría."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd

from .functional_utils import filter_sales_by_category, filter_sales_by_client, total_amount
from .sale import Sale

CSV_COLUMNS = ("sale_id", "client_id", "product", "category", "amount", "date")


class SalesCollection:
    """Contiene una lista de ventas con identificador único."""

    def __init__(self, sales: Iterable[Sale]) -> None:
        self._sales: tuple[Sale, ...] = tuple(sales)
        identifiers: set[str] = set()
        for sale in self._sales:
            if sale.sale_id in identifiers:
                raise ValueError(f"sale_id duplicado: {sale.sale_id}.")
            identifiers.add(sale.sale_id)

    @classmethod
    def from_csv(cls, path: Path | str) -> SalesCollection:
        """Carga las ventas desde un CSV con las columnas del enunciado."""
        with open(path, "r", encoding="utf-8", newline="") as fichero:
            reader = csv.DictReader(fichero)
            missing = [column for column in CSV_COLUMNS if column not in (reader.fieldnames or [])]
            if missing:
                raise ValueError(f"Faltan columnas en {path}: {', '.join(missing)}.")
            return cls(Sale.from_record(row) for row in reader)

    def __len__(self) -> int:
        return len(self._sales)

    def __iter__(self) -> Iterator[Sale]:
        return iter(self._sales)

    def sales_by_client(self, client_id: int) -> list[Sale]:
        """Todas las ventas de un cliente."""
        return filter_sales_by_client(self._sales, client_id)

    def total_amount_by_client(self, client_id: int) -> float:
        """Suma de los importes de un cliente."""
        return total_amount(self.sales_by_client(client_id))

    def total_amount_by_category(self, category: str) -> float:
        """Suma de los importes de una categoría."""
        return total_amount(filter_sales_by_category(self._sales, category))

    def average_sale_by_client(self, client_id: int) -> float:
        """Gasto medio por venta de un cliente; 0.0 si no tiene ventas."""
        sales = self.sales_by_client(client_id)
        if not sales:
            return 0.0
        return total_amount(sales) / len(sales)

    def categories(self) -> list[str]:
        """Categorías presentes, en orden de primera aparición."""
        return list(dict.fromkeys(sale.category for sale in self._sales))

    def to_dataframe(self) -> pd.DataFrame:
        """Devuelve las ventas como DataFrame, con la fecha como datetime."""
        frame = pd.DataFrame([sale.to_dict() for sale in self._sales], columns=list(CSV_COLUMNS))
        frame["date"] = pd.to_datetime(frame["date"])
        return frame
