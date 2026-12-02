"""Local Register adries occurrence queries; no postal assignments are inferred."""

import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from services.geography_service import get_district, get_municipality, get_region

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "psc.json"
OCCURRENCE_PROFILE = "register-adries-psc-occurrences-v1"
OCCURRENCE_FIELDS = frozenset({"psc", "municipalityCode", "districtCode", "regionCode"})


class PSCInvalidFormatError(ValueError):
    pass


class PSCNotFoundError(KeyError):
    pass


def normalize_psc(psc: str) -> str:
    return psc.replace(" ", "")


def validate_psc_format(psc: str) -> str:
    normalized = normalize_psc(psc)
    if not re.fullmatch(r"[0-9]{5}", normalized):
        raise PSCInvalidFormatError(psc)
    return normalized


def _text(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c)).casefold()


@lru_cache(maxsize=1)
def _snapshot():
    with DATA_FILE.open(encoding="utf-8") as handle:
        result = json.load(handle)
    if (set(result) != {"metadata", "psc"} or result["metadata"].get("profile") != OCCURRENCE_PROFILE
            or not isinstance(result["psc"], list) or not result["psc"]):
        raise ValueError("Unsupported PSC occurrence snapshot")
    return result


@lru_cache(maxsize=1)
def load_psc_records():
    records = []
    previous = None
    for row in _snapshot()["psc"]:
        if set(row) != OCCURRENCE_FIELDS or not all(isinstance(value, str) for value in row.values()):
            raise ValueError("Invalid PSC occurrence shape")
        key = (row["psc"], row["municipalityCode"])
        if not re.fullmatch(r"[0-9]{5}", key[0]) or key[0] == "00000" or previous is not None and key <= previous:
            raise ValueError("Invalid, duplicate or unsorted PSC occurrence")
        previous = key
        municipality = get_municipality(row["municipalityCode"])
        district = get_district(row["districtCode"])
        region = get_region(row["regionCode"])
        if any(municipality[field] != row[field] for field in ("districtCode", "regionCode")) or district["regionCode"] != row["regionCode"]:
            raise ValueError("Conflicting PSC occurrence geography")
        records.append({**row, "municipality": municipality["name"], "district": district["name"],
                        "region": region["name"], "country": "Slovakia"})
    return records


@lru_cache(maxsize=1)
def index_psc_data():
    index = defaultdict(list)
    for record in load_psc_records():
        index[record["psc"]].append(record)
    return dict(index)


def _resolve_geography(match):
    return {"municipality": get_municipality(match["municipalityCode"]), "district": get_district(match["districtCode"]),
            "region": get_region(match["regionCode"])}


def lookup_psc(psc: str, include_geography: bool = False):
    normalized = validate_psc_format(psc)
    records = index_psc_data().get(normalized)
    if not records:
        raise PSCNotFoundError(normalized)
    matches = [dict(record) for record in records]
    if include_geography:
        for match in matches:
            match["geography"] = _resolve_geography(match)
    return {**matches[0], "matchCount": len(matches), "matches": matches}


def filter_psc_records(filters=None):
    filters = filters or {}
    if filters.get("hasGeography") is False:
        return []
    records = index_psc_data().get(filters["psc"], []) if "psc" in filters else load_psc_records()
    exact = [(key, filters[key]) for key in ("regionCode", "districtCode", "municipalityCode") if key in filters]
    name = _text(filters.get("municipalityName", ""))
    return [record for record in records if all(record[key] == value for key, value in exact)
            and (not name or name in _text(record["municipality"]))]


def search_psc_records(query: str):
    text = query.strip()
    compact = normalize_psc(text)
    if len(text) < 2 or (compact.isnumeric() and not compact.isascii()):
        raise PSCInvalidFormatError(query)
    if re.fullmatch(r"[0-9][0-9 ]*", text):
        if not re.fullmatch(r"[0-9]{2,5}", compact):
            raise PSCInvalidFormatError(query)
        return [r for r in load_psc_records() if r["psc"].startswith(compact)]
    needle = _text(text)
    return [r for r in load_psc_records() if needle in _text(r["municipality"])]


def get_psc_stats():
    records = load_psc_records()
    indexed = index_psc_data()
    metadata = _snapshot()["metadata"]
    counts = {field: {"count": len(records), "percentage": 100.0} for field in ("municipalityCode", "districtCode", "regionCode")}
    return {"recordCount": len(records), "uniquePscCount": len(indexed),
            "multiMatchPscCount": sum(len(matches) > 1 for matches in indexed.values()),
            "geographyCoverage": counts, "coverage": "partial",
            "source": {"name": metadata["source"], "licenceStatus": "Verified CC0-1.0 occurrence source; geography separately attributed."}}
