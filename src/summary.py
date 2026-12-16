"""Recompute aggregate metrics from the submitted daily summary."""
import csv
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def daily():
    with (ROOT/"results/daily_paper_trading.csv").open(newline="",encoding="utf-8") as file:
        return list(csv.DictReader(file))
def summary():
    rows=daily()
    initial=Decimal("100000.00")
    final=Decimal(rows[-1]["end_equity"])
    return {"starting_equity":initial,"final_equity":final,
        "return_percent":(final-initial)/initial*100,
        **{key:sum(int(row[key]) for row in rows)
            for key in ("runs","iterations","orders","reflections")}}
if __name__=="__main__":
    for key,value in summary().items():
        print(f"{key}: {value}")
