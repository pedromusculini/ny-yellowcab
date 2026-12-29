"""Draw docs/overview.svg (trips per hour and revenue per month) from the CSVs in docs/.

Usage:
    python scripts/make_overview.py
"""
from __future__ import annotations

import csv
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def read(name: str) -> list[list[str]]:
    with open(DOCS / name, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def panel(title: str, labels: list[str], values: list[float], top: int, fmt) -> list[str]:
    left, width, height = 40, 880, 190
    slot = width / len(values)
    out = [f'<text x="{left}" y="{top}" font-size="18" font-weight="bold">{title}</text>']
    base = top + 30 + height
    for i, (label, value) in enumerate(zip(labels, values)):
        h = height * value / max(values)
        x = left + i * slot + slot * 0.15
        mid = x + slot * 0.35
        out.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{slot * 0.7:.1f}" height="{h:.1f}" fill="#2a6fb0"/>')
        out.append(f'<text x="{mid:.1f}" y="{base - h - 5:.1f}" font-size="11" text-anchor="middle">{fmt(value)}</text>')
        out.append(f'<text x="{mid:.1f}" y="{base + 16}" font-size="12" text-anchor="middle">{label}</text>')
    return out


def main() -> None:
    hourly = read("hourly_trips.csv")
    monthly = read("monthly_revenue.csv")
    trips = [float(r[1]) for r in hourly]
    revenue = [float(r[1]) for r in monthly]
    total = f"{sum(trips) / 1e6:.1f}M trips, US$ {sum(revenue) / 1e6:.0f}M revenue"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600" font-family="Segoe UI, Arial, sans-serif" fill="#1f2937">',
        '<rect width="960" height="600" fill="#ffffff"/>',
        f'<text x="40" y="36" font-size="22" font-weight="bold">NYC Yellow Taxi: {total}</text>',
        *panel("Trips by pickup hour (millions)", [r[0] for r in hourly], trips, 76, lambda v: f"{v / 1e6:.1f}"),
        *panel("Revenue by month (US$ millions)", [r[0] for r in monthly], revenue, 350, lambda v: f"{v / 1e6:.0f}"),
        "</svg>",
    ]
    (DOCS / "overview.svg").write_text("\n".join(svg) + "\n", encoding="utf-8", newline="\n")
    print(total)


if __name__ == "__main__":
    main()
