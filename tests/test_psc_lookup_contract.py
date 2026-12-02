"""Grouped storage must never leak as a logical lookup match."""

import hashlib
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from main import app
from services.psc_service import (
    index_psc_data,
    load_psc_records,
    lookup_psc,
)


@pytest.mark.parametrize("include", [False, True])
def test_real_grouped_lookup_parity_and_primary(include):
    client = TestClient(app)
    suffix = "?include=geography" if include else ""
    response = client.get("/v1/psc/01001" + suffix)
    assert response.status_code == 200
    lookup = response.json()["data"]
    listed = client.get("/v1/psc?psc=01001").json()["data"]["items"]
    searched = client.get("/v1/psc/search?q=01001").json()["data"]["items"]
    assert lookup["matchCount"] == len(lookup["matches"]) == 2
    flat = [{k: v for k, v in match.items() if k != "geography"} for match in lookup["matches"]]
    assert flat == listed == sorted(flat, key=lambda row: row["municipalityCode"])
    assert len({r["municipalityCode"] for r in flat}) == 2
    assert all(not ({"city", "deliveryPost", "validFrom", "validTo"} & r.keys()) for r in flat)
    assert sorted(flat, key=lambda r: r["municipalityCode"]) == sorted(searched, key=lambda r: r["municipalityCode"])
    assert all("matches" not in m and "matchCount" not in m for m in flat)
    assert {k: v for k, v in lookup.items() if k not in {"matches", "matchCount"}} == lookup["matches"][0]
    assert lookup == client.get("/v1/psc/01001" + suffix).json()["data"]
    if include:
        for match in lookup["matches"]:
            for kind in ("municipality", "district", "region"):
                assert match["geography"][kind]["code"] == match[kind + "Code"]
        assert lookup["geography"] == lookup["matches"][0]["geography"]


def test_all_indexed_matches_flat_and_single_match_preserved():
    assert sum(map(len, index_psc_data().values())) == len(load_psc_records()) == 3258
    for code, records in index_psc_data().items():
        assert all("matches" not in record for record in records)
        if len(records) == 1:
            result = lookup_psc(code)
            assert result["matchCount"] == 1
            assert result["matches"] == records


def test_multiple_postal_codes_and_special_geography():
    records = load_psc_records()
    assert len({r["psc"] for r in records if r["municipalityCode"] == "528595"}) > 1
    assert {"500267", "518581", "518638"} <= {r["municipalityCode"] for r in records}
    assert "04454" not in index_psc_data()


@pytest.mark.parametrize("url,status,code", [
    ("/v1/psc/99A99", 400, "INVALID_FORMAT"),
    ("/v1/psc/01001?include=bad", 400, "INVALID_FORMAT"),
    ("/v1/psc/99999", 404, "NOT_FOUND"),
])
def test_lookup_errors_unchanged(url, status, code):
    response = TestClient(app).get(url)
    assert response.status_code == status
    assert response.json()["error"]["code"] == code


def test_reviewed_occurrence_snapshot_and_body_cache():
    # Canonical Git bytes make this strict check independent of CRLF checkout.
    canonical = Path("data/psc.json").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(canonical).hexdigest() == "41e265efcafbb2b248484a82edbd3b04d3d2d74ac96ff465a9b3297a263264ab"
    client = TestClient(app)
    response = client.get("/v1/psc/01001")
    etag = '"' + hashlib.sha256(response.content).hexdigest()[:32] + '"'
    assert response.headers["etag"] == etag
    assert response.headers["last-modified"] == "Tue, 01 Dec 2026 00:00:00 GMT"
    assert response.headers["cache-control"] == "public, max-age=86400"
    conditional = client.get("/v1/psc/01001", headers={"If-None-Match": etag})
    assert conditional.status_code == 304
    assert conditional.content == b""


@pytest.mark.parametrize("url, last_modified", [
    ("/v1/psc/01001", "Tue, 01 Dec 2026 00:00:00 GMT"),
    ("/v1/sources", "Wed, 02 Dec 2026 00:00:00 GMT"),
    ("/v1/sources/psc", "Wed, 02 Dec 2026 00:00:00 GMT"),
])
def test_migration_invalidates_old_last_modified(url, last_modified):
    response = TestClient(app).get(url, headers={"If-Modified-Since": "Fri, 27 Nov 2026 00:00:00 GMT"})
    assert response.status_code == 200
    assert response.headers["last-modified"] == last_modified
