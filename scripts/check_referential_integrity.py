#!/usr/bin/env python3
"""Check geography references and independent election-native consistency."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.import_utils import collect_referential_integrity_errors


def check_staged_geography(stage: Path) -> list[str]:
    """Check every named reference before promoting a new geography pair."""
    kinds = ("regions", "districts", "municipalities")
    lookups = {kind: {row["code"]: row for row in json.loads((stage / f"{kind}.json").read_bytes())[kind]}
               for kind in kinds}
    errors = []

    def visit(value, label):
        if isinstance(value, list):
            for i, child in enumerate(value):
                visit(child, f"{label}[{i}]")
        elif isinstance(value, dict):
            for field, kind in zip(("regionCode", "districtCode", "municipalityCode"), kinds):
                code = value.get(field)
                if code is not None and code not in lookups[kind]:
                    errors.append(f"{label}: unknown {field} {code}")
            town = lookups["municipalities"].get(value.get("municipalityCode"))
            district = lookups["districts"].get(value.get("districtCode"))
            for expected in (town, district):
                if expected:
                    for field in ("regionCode", "districtCode"):
                        if value.get(field) is not None and field in expected and value[field] != expected[field]:
                            errors.append(f"{label}: conflicting {field}")
            for key, child in value.items():
                visit(child, f"{label}.{key}")

    for path in sorted(stage.glob("*.json")):
        # Election-native historical codes have already been checked by the
        # dedicated validator; they are not current geography foreign keys.
        if path.name != "elections_nrsr_2023.json":
            visit(json.loads(path.read_bytes()), path.name)
    return errors


def collect_errors(data_dir: Path | None = None) -> list[str]:
    data_dir = data_dir or ROOT / "data"
    errors = collect_referential_integrity_errors(data_dir)
    # Election relationships are internal to the historical election dictionary.
    # No FK to current municipalities (especially not Cudzina / 599999).
    if (data_dir / "elections_nrsr_2023.json").is_file():
        from scripts.validate_datasets import validate_elections_dataset
        report = validate_elections_dataset(data_dir / "elections_nrsr_2023.json")
        errors.extend(f"elections: {issue.path}: {issue.message}" for issue in report.errors)
    return errors


def main() -> int:
    errors = collect_errors()

    if errors:
        print("Referential integrity check failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Referential integrity check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
