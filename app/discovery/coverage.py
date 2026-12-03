"""Reporte de cobertura mínima del relevamiento."""

from __future__ import annotations

import json

from app.discovery.repository import count_coverage


def print_coverage_report() -> int:
    data = count_coverage()
    print(json.dumps(data, indent=2, ensure_ascii=False))
    mins = data["minimums"]
    ok = all(mins.values())
    print("---")
    print(
        f"UY>={data['uy_counterparties']}/6  MX>={data['mx_counterparties']}/4  "
        f"ERPs>={data['erps']}/2  canales={data['channels_active_by_type']}"
    )
    print(f"Cumple mínimos: {'sí' if ok else 'no'}")
    return 0 if ok else 1