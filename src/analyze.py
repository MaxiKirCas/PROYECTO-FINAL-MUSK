"""Script principal: lee los datos, calcula las 10 métricas y genera el informe JSON."""

from __future__ import annotations

import argparse
import json
import sys
from operator import attrgetter
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import Client
from src.client_collection import ClientCollection
from src.functional_utils import count_by, filter_sales_by_category, round_money, total_amount
from src.sales_collection import SalesCollection

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLIENTS_PATH = PROJECT_ROOT / "data" / "clients.json"
SALES_PATH = PROJECT_ROOT / "data" / "sales.csv"
REPORT_PATH = PROJECT_ROOT / "final_report.json"
HIGH_SPENDING_THRESHOLD = 500.0
FOCUS_CATEGORY = "Electronics"


class DataIntegrityError(ValueError):
    """Hay ventas asociadas a clientes que no existen en el JSON."""


def load_data(
    clients_path: Path | str = CLIENTS_PATH,
    sales_path: Path | str = SALES_PATH,
) -> tuple[ClientCollection, SalesCollection]:
    """Lee los dos ficheros de entrada y crea las colecciones de objetos."""
    return ClientCollection.from_json(clients_path), SalesCollection.from_csv(sales_path)


def merge_clients_and_sales(clients: ClientCollection, sales: SalesCollection) -> pd.DataFrame:
    """Cruza ventas y clientes con pandas y rechaza ventas sin cliente."""
    merged = sales.to_dataframe().merge(
        clients.to_dataframe(),
        on="client_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    orphans = merged.loc[merged["_merge"] == "left_only", "sale_id"].tolist()
    if orphans:
        raise DataIntegrityError(f"Ventas sin cliente asociado: {', '.join(orphans)}.")
    return merged.drop(columns="_merge")


def total_clients(clients: ClientCollection) -> int:
    """Cálculo 1: número total de clientes."""
    return len(clients)


def total_sales(sales: SalesCollection) -> int:
    """Cálculo 2: número total de ventas."""
    return len(sales)


def total_revenue(sales: SalesCollection) -> float:
    """Ingresos totales de todas las ventas."""
    return round_money(total_amount(sales))


def client_metrics(clients: ClientCollection, sales: SalesCollection) -> list[dict[str, Any]]:
    """Cálculos 3, 4 y 5: gasto total, número de ventas y gasto medio por cliente."""
    metrics = []
    for client in clients:
        metrics.append(
            {
                "client_id": client.client_id,
                "name": client.name,
                "total_spent": round_money(sales.total_amount_by_client(client.client_id)),
                "sale_count": len(sales.sales_by_client(client.client_id)),
                "average_sale": round_money(sales.average_sale_by_client(client.client_id)),
            }
        )
    return metrics


def top_client_by_country(clients: ClientCollection, sales: SalesCollection) -> dict[str, str]:
    """Cálculo 6: cliente con mayor gasto de cada país."""
    result: dict[str, str] = {}
    for country in clients.countries():
        best: Client | None = None
        best_total = 0.0
        for client in clients.clients_by_country(country):
            spent = sales.total_amount_by_client(client.client_id)
            if best is None or spent > best_total:
                best, best_total = client, spent
        if best is not None:
            result[country] = best.name
    return result


def sales_by_category(merged: pd.DataFrame) -> dict[str, float]:
    """Cálculo 7: total vendido por categoría, con pandas."""
    totals = merged.groupby("category", sort=False)["amount"].sum()
    return {str(category): round_money(float(total)) for category, total in totals.items()}


def category_sales_count_by_client(sales: SalesCollection, category: str) -> dict[int, int]:
    """Número de ventas de una categoría por cliente."""
    return count_by(filter_sales_by_category(sales, category), attrgetter("client_id"))


def top_client_in_category(
    clients: ClientCollection, sales: SalesCollection, category: str
) -> tuple[Client, int] | None:
    """Cálculo 8: cliente con más ventas en una categoría y su número de ventas."""
    counts = category_sales_count_by_client(sales, category)
    if not counts:
        return None
    best_id = min(counts, key=lambda client_id: (-counts[client_id], client_id))
    return clients.get_client_by_id(best_id), counts[best_id]


def rank_clients_by_category(
    metrics: Sequence[dict[str, Any]], category_counts: dict[int, int]
) -> list[dict[str, Any]]:
    """Ordena los clientes por ventas en la categoría; desempata por client_id."""
    return sorted(metrics, key=lambda row: (-category_counts.get(row["client_id"], 0), row["client_id"]))


def high_spending_clients(
    clients: ClientCollection, sales: SalesCollection, threshold: float
) -> list[str]:
    """Cálculo 9: clientes cuyo gasto total supera el umbral."""
    names = []
    for client in clients:
        if sales.total_amount_by_client(client.client_id) > threshold:
            names.append(client.name)
    return names


def monthly_sales(merged: pd.DataFrame) -> dict[str, float]:
    """Cálculo 10: total vendido en cada mes (periodo AAAA-MM), con pandas."""
    if merged.empty:
        return {}
    periods = pd.to_datetime(merged["date"]).dt.to_period("M")
    totals = merged.groupby(periods)["amount"].sum().sort_index()
    return {str(period): round_money(float(total)) for period, total in totals.items()}


def build_report(
    clients: ClientCollection,
    sales: SalesCollection,
    *,
    threshold: float = HIGH_SPENDING_THRESHOLD,
    focus_category: str = FOCUS_CATEGORY,
) -> dict[str, Any]:
    """Construye el informe final con la estructura exacta del enunciado."""
    merged = merge_clients_and_sales(clients, sales)
    category_counts = category_sales_count_by_client(sales, focus_category)
    return {
        "summary": {
            "total_clients": total_clients(clients),
            "total_sales": total_sales(sales),
            "total_revenue": total_revenue(sales),
        },
        "clients": rank_clients_by_category(client_metrics(clients, sales), category_counts),
        "top_client_by_country": top_client_by_country(clients, sales),
        "sales_by_category": sales_by_category(merged),
        "high_spending_clients": high_spending_clients(clients, sales, threshold),
        "monthly_sales": monthly_sales(merged),
    }


def generate_report(
    clients_path: Path | str = CLIENTS_PATH,
    sales_path: Path | str = SALES_PATH,
    *,
    threshold: float = HIGH_SPENDING_THRESHOLD,
    focus_category: str = FOCUS_CATEGORY,
) -> dict[str, Any]:
    """Lee los datos, crea los objetos y devuelve el informe final."""
    clients, sales = load_data(clients_path, sales_path)
    return build_report(clients, sales, threshold=threshold, focus_category=focus_category)


def save_report(report: dict[str, Any], path: Path | str = REPORT_PATH) -> Path:
    """Guarda el informe en JSON con codificación UTF-8."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    return destination


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Genera el informe final de clientes y ventas.")
    parser.add_argument("--clients", type=Path, default=CLIENTS_PATH, help="JSON de clientes")
    parser.add_argument("--sales", type=Path, default=SALES_PATH, help="CSV de ventas")
    parser.add_argument("--output", type=Path, default=REPORT_PATH, help="ruta del informe JSON")
    parser.add_argument("--threshold", type=float, default=HIGH_SPENDING_THRESHOLD, help="umbral de gasto alto")
    parser.add_argument("--category", default=FOCUS_CATEGORY, help="categoría del cálculo 8")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        clients, sales = load_data(args.clients, args.sales)
        report = build_report(clients, sales, threshold=args.threshold, focus_category=args.category)
        destination = save_report(report, args.output)
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    summary = report["summary"]
    print(f"Informe guardado en {destination}")
    print(
        f"Clientes: {summary['total_clients']} | Ventas: {summary['total_sales']} | "
        f"Ingresos totales: {summary['total_revenue']:.2f}"
    )
    leader = top_client_in_category(clients, sales, args.category)
    if leader is None:
        print(f"No hay ventas en la categoría {args.category}.")
    else:
        client, count = leader
        print(f"Cliente con más ventas en {args.category}: {client.name} ({count} ventas)")
    high = report["high_spending_clients"]
    print(f"Clientes con gasto superior a {args.threshold:.2f}: {len(high)} ({', '.join(high) or 'ninguno'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
