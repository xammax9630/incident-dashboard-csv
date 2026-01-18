#!/usr/bin/env python3
"""
dashboard_from_csv.py

Script para gerar um resumo de métricas a partir de um CSV de incidentes. O script calcula o total de incidentes e contagens por severidade e categoria e exporta um CSV de resumo.

Criado: 2026-01-18

Uso:
  python dashboard_from_csv.py --input incidents.csv --output summary.csv

O arquivo de entrada deve ser um CSV com cabeçalhos incluindo pelo menos as colunas `timestamp`, `host`, `categoria` (ou `category`), `severidade` (ou `severity`) e `descricao`. Os valores de categoria e severidade serão utilizados para computar as contagens.
"""

import csv
import argparse
from collections import Counter
from pathlib import Path
from datetime import datetime


def parse_arguments() -> argparse.Namespace:
    """Define e analisa os argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Gerar métricas de resumo a partir de um arquivo CSV de incidentes."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Caminho para o arquivo CSV de entrada com os incidentes."
    )
    parser.add_argument(
        "--output",
        help=(
            "Caminho para o arquivo CSV de saída contendo o resumo. "
            "Se omitido, cria um arquivo no formato 'dashboard_<timestamp>.csv' no diretório atual."
        ),
    )
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Codificação do CSV de entrada (padrão: utf-8).",
    )
    return parser.parse_args()


def read_incidents(filepath: str, encoding: str) -> list:
    """Lê o arquivo CSV e retorna uma lista de dicionários representando incidentes."""
    incidents: list = []
    with open(filepath, mode="r", encoding=encoding, newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            incidents.append(row)
    return incidents


def compute_metrics(incidents: list) -> tuple:
    """Computa o total de incidentes e as contagens por severidade e categoria."""
    total = len(incidents)
    severity_counter: Counter = Counter()
    category_counter: Counter = Counter()
    for incident in incidents:
        # Aceita tanto os cabeçalhos em português quanto em inglês
        severity = incident.get("severidade") or incident.get("severity") or "Unknown"
        category = incident.get("categoria") or incident.get("category") or "Unknown"
        severity = severity.strip() if isinstance(severity, str) else str(severity)
        category = category.strip() if isinstance(category, str) else str(category)
        severity_counter[severity] += 1
        category_counter[category] += 1
    return total, severity_counter, category_counter


def write_summary(total: int, severity_counter: Counter, category_counter: Counter, output_path: Path) -> None:
    """Escreve o CSV de resumo com métricas de incidente."""
    with open(output_path, mode="w", encoding="utf-8", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["metric", "value"])
        writer.writerow(["total_incidents", total])
        for severity, count in severity_counter.items():
            writer.writerow([f"severity_{severity}", count])
        for category, count in category_counter.items():
            writer.writerow([f"category_{category}", count])


def main() -> None:
    args = parse_arguments()
    incidents = read_incidents(args.input, args.encoding)
    total, severity_counter, category_counter = compute_metrics(incidents)

    if args.output:
        output_path = Path(args.output)
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(f"dashboard_{timestamp}.csv")

    write_summary(total, severity_counter, category_counter, output_path)
    print(f"Resumo de métricas salvo em {output_path}")


if __name__ == "__main__":
    main()
