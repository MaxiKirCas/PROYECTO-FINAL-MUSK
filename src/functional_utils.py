"""Funciones puras para filtrar, transformar y agregar ventas.

Ninguna función modifica sus argumentos: todas devuelven estructuras nuevas.
"""

from __future__ import annotations

from collections import Counter
from datetime import date
from functools import reduce
from operator import add, attrgetter
from typing import Callable, Hashable, Iterable, TypeVar

from .sale import Sale

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)

_amount = attrgetter("amount")


def filter_sales_by_category(sales: Iterable[Sale], category: str) -> list[Sale]:
    """Ventas de una categoría concreta."""
    return list(filter(lambda sale: sale.category == category, sales))


def filter_sales_by_client(sales: Iterable[Sale], client_id: int) -> list[Sale]:
    """Ventas de un cliente concreto."""
    return list(filter(lambda sale: sale.client_id == client_id, sales))


def filter_sales_by_month(sales: Iterable[Sale], year: int, month: int) -> list[Sale]:
    """Ventas realizadas en un mes de un año."""
    return list(filter(lambda sale: (sale.date.year, sale.date.month) == (year, month), sales))


def filter_sales_between(sales: Iterable[Sale], start: date, end: date) -> list[Sale]:
    """Ventas con fecha dentro del intervalo cerrado [start, end]."""
    if start > end:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")
    return list(filter(lambda sale: start <= sale.date <= end, sales))


def amounts(sales: Iterable[Sale]) -> list[float]:
    """Importes de las ventas, en el mismo orden."""
    return list(map(_amount, sales))


def total_amount(sales: Iterable[Sale]) -> float:
    """Suma de los importes de las ventas."""
    return reduce(add, amounts(sales), 0.0)


def count_by(items: Iterable[T], key: Callable[[T], K]) -> dict[K, int]:
    """Número de elementos por cada valor de la clave, en orden de aparición."""
    return dict(Counter(map(key, items)))


def group_by(items: Iterable[T], key: Callable[[T], K]) -> dict[K, list[T]]:
    """Agrupa los elementos por el valor de la clave, conservando el orden."""
    groups: dict[K, list[T]] = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    return groups


def round_money(value: float) -> float:
    """Redondea un importe a céntimos."""
    return round(value, 2)
