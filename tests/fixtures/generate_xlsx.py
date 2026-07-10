"""Генерация xlsx-fixture из CSV."""
from pathlib import Path

import openpyxl
import csv

fixtures = Path(__file__).resolve().parents[1] / "fixtures" / "banks"
csv_path = fixtures / "sber_sample.csv"
xlsx_path = fixtures / "sber_sample.xlsx"

wb = openpyxl.Workbook()
ws = wb.active

with open(csv_path, encoding="utf-8") as f:
    reader = csv.reader(f, delimiter=";")
    for row in reader:
        ws.append(row)

wb.save(xlsx_path)
print(f"Created {xlsx_path}")
