"""Build the bilingual (English / 中文) interactive dashboard at docs/index.html.

Reads the reproducible CSV / JSON outputs in this folder; no network access needed.
Run:  python analysis/build_dashboard.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "index.html"


def read(name):
    with (HERE / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


data = {
    "sales": read("monthly_sales.csv"),
    "config": read("config_evidence.csv"),
    "candidates": read("candidate_evidence_v31.csv"),
    "metrics": read("results/metrics.csv"),
    "forecast": read("results/forecast.csv"),
    "demand": read("results/demand.csv"),
    "opportunity": read("results/opportunity.csv"),
    "review": read("results/review_queue.csv"),
    "v31": json.loads((HERE / "v31_data.json").read_text(encoding="utf-8")),
}
# keep only the fields the page uses, to keep the file small
data["sales"] = [{k: r[k] for k in ("model", "month", "sales")} for r in data["sales"]]
data["forecast"] = [r for r in data["forecast"] if r["method"] in ("MA3", "HistGB+peer")]
data["v31"].pop("candidates", None)

TEMPLATE = (HERE / "dashboard_template.html").read_text(encoding="utf-8")
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))),
               encoding="utf-8")
print("wrote", OUT, f"{OUT.stat().st_size/1024:.0f} KB")
