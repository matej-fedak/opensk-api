"""Public source catalogue tests.

`/v1/sources` exposes a curated projection of the internal registry. These
tests pin the public schema, the public/internal field boundary, and the
deterministic status/coverage/licence mapping for all registered domains.
"""

from fastapi.testclient import TestClient

from main import app
from schemas.common import PSC_LAST_UPDATED, SOURCES_LAST_UPDATED


client = TestClient(app)

EXPECTED_IDS = [
    "regions",
    "districts",
    "municipalities",
    "psc",
    "banks",
    "holidays",
    "companies",
    "vatRegistrations",
    "tradeRegistrations",
    "streets",
    "healthcareFacilities",
    "procurementNotices",
    "schoolsDirectory",
    "phoneAreas",
    "vehicleRegistrationCodes",
    "courtDecisions",
    "elections",
    "exchangeRates",
    "schoolFacilityCounts",
    "euFunds",
]

EXPECTED_STATUS = {
    "regions": "production",
    "districts": "production",
    "municipalities": "production",
    "psc": "production",
    "banks": "production",
    "holidays": "production",
    "companies": "seed",
    "vatRegistrations": "research",
    "tradeRegistrations": "blocked",
    "streets": "blocked",
    "healthcareFacilities": "blocked",
    "procurementNotices": "production",
    "schoolsDirectory": "blocked",
    "phoneAreas": "production",
    "vehicleRegistrationCodes": "historical",
    "courtDecisions": "blocked",
    "elections": "production",
    "exchangeRates": "production",
    "schoolFacilityCounts": "production",
    "euFunds": "production",
}

EXPECTED_COVERAGE = {
    "regions": "complete",
    "districts": "complete",
    "municipalities": "complete",
    "psc": "partial",
    "banks": "complete",
    "holidays": "partial",
    "companies": "seed",
    "vatRegistrations": None,
    "tradeRegistrations": None,
    "streets": None,
    "healthcareFacilities": None,
    "procurementNotices": "partial",
    "schoolsDirectory": None,
    "phoneAreas": "complete",
    "vehicleRegistrationCodes": "complete",
    "courtDecisions": None,
    "elections": "complete",
    "exchangeRates": "complete",
    "schoolFacilityCounts": "complete",
    "euFunds": "partial",
}

EXPECTED_LICENCE_STATUS = {
    "regions": "verified",
    "districts": "verified",
    "municipalities": "verified",
    "psc": "verified",
    "banks": "verified",
    "holidays": "verified",
    "companies": "identified",
    "vatRegistrations": "identified",
    "tradeRegistrations": "blocked",
    "streets": "blocked",
    "healthcareFacilities": "blocked",
    "procurementNotices": "verified",
    "schoolsDirectory": "blocked",
    "phoneAreas": "verified",
    "vehicleRegistrationCodes": "verified",
    "courtDecisions": "blocked",
    "elections": "verified",
    "exchangeRates": "verified",
    "schoolFacilityCounts": "identified",
    "euFunds": "verified",
}

PUBLIC_ENTRY_KEYS = {
    "id",
    "name",
    "status",
    "coverage",
    "source",
    "licence",
    "attribution",
    "lastUpdated",
    "lastChecked",
    "updateCadence",
    "limitations",
}

INTERNAL_ONLY_KEYS = {
    "licenceStatus",
    "redistributionStatus",
    "riskLevel",
    "nextAction",
    "notes",
    "sourceFileUrl",
    "sourceDocumentationUrl",
    "candidateSourceUrls",
    "updateFrequency",
}


def _list_entries(*, params: str = "") -> list[dict[str, object]]:
    response = client.get(f"/v1/sources{params}")
    assert response.status_code == 200
    body = response.json()
    assert body["error"] is None
    assert body["metadata"]["version"] == "v1"
    return body["data"]


def test_sources_list_exposes_all_registered_domains() -> None:
    entries = _list_entries()
    assert [entry["id"] for entry in entries] == EXPECTED_IDS
    assert len(entries) == 20


def test_sources_list_uses_standard_envelope_and_static_cache() -> None:
    response = client.get("/v1/sources")
    assert response.json()["metadata"]["source"] == "OpenSK API curated source catalogue"
    assert response.json()["metadata"]["lastUpdated"] == SOURCES_LAST_UPDATED
    assert response.headers["cache-control"] == "public, max-age=86400"


def test_public_projection_contains_only_public_keys() -> None:
    for entry in _list_entries():
        assert set(entry) == PUBLIC_ENTRY_KEYS
        intersection = set(entry) & INTERNAL_ONLY_KEYS
        assert not intersection, f"internal field leaked: {intersection}"
        assert isinstance(entry["limitations"], list)


def test_status_mapping_is_deterministic_for_all_domains() -> None:
    entries = {entry["id"]: entry for entry in _list_entries()}
    for source_id, expected in EXPECTED_STATUS.items():
        assert entries[source_id]["status"] == expected, source_id


def test_coverage_mapping_is_deterministic_for_all_domains() -> None:
    entries = {entry["id"]: entry for entry in _list_entries()}
    for source_id, expected in EXPECTED_COVERAGE.items():
        assert entries[source_id]["coverage"] == expected, source_id


def test_licence_status_mapping_is_deterministic_for_all_domains() -> None:
    entries = {entry["id"]: entry for entry in _list_entries()}
    for source_id, expected in EXPECTED_LICENCE_STATUS.items():
        assert entries[source_id]["licence"]["status"] == expected, source_id


def test_reviewed_source_bases_are_not_interchangeable() -> None:
    entries = {entry["id"]: entry for entry in _list_entries()}
    assert entries["psc"]["licence"]["status"] == "verified"
    assert entries["psc"]["licence"]["termsUrl"] == "https://creativecommons.org/publicdomain/zero/1.0/"
    assert "CC BY 4.0" in entries["psc"]["attribution"]
    assert "Eurostat is not responsible" in entries["regions"]["attribution"]
    assert entries["holidays"]["licence"]["termsUrl"] == entries["vehicleRegistrationCodes"]["licence"]["termsUrl"]
    assert entries["schoolFacilityCounts"]["licence"]["name"] == "Creative Commons BY (version not specified)"
    assert "version not separately identified" in entries["euFunds"]["licence"]["name"]
    assert "rpo" not in entries["companies"]["source"]["url"].lower()
    for source_id in ("districts", "municipalities", "psc"):
        assert "portalvs" not in str(entries[source_id]).lower()


def test_source_catalogue_freshness_is_not_psc_acquisition() -> None:
    response = client.get("/v1/sources/psc")
    assert response.json()["data"]["lastUpdated"] == PSC_LAST_UPDATED
    assert response.json()["metadata"]["lastUpdated"] == SOURCES_LAST_UPDATED
    assert response.headers["last-modified"] == client.get("/v1/sources").headers["last-modified"]
    assert client.get("/v1/sources/psc", headers={"If-Modified-Since": "Tue, 01 Dec 2026 00:00:00 GMT"}).status_code == 200
    assert client.get("/v1/sources/psc", headers={"If-None-Match": response.headers["etag"]}).status_code == 304


def test_source_detail_returns_single_entry() -> None:
    response = client.get("/v1/sources/procurementNotices")
    assert response.status_code == 200
    entry = response.json()["data"]
    assert entry["id"] == "procurementNotices"
    assert entry["status"] == "production"
    assert entry["coverage"] == "partial"
    assert "TED" in entry["source"]["name"]
    assert entry["licence"]["termsUrl"].startswith("https://")
    assert len(entry["limitations"]) == 3


def test_source_detail_for_blocked_domain_does_not_look_available() -> None:
    response = client.get("/v1/sources/courtDecisions")
    assert response.status_code == 200
    entry = response.json()["data"]
    assert entry["status"] == "blocked"
    assert entry["coverage"] is None
    assert entry["licence"]["status"] == "blocked"
    assert entry["lastUpdated"] is None


def test_unknown_source_returns_standard_404_envelope() -> None:
    response = client.get("/v1/sources/unknownSource")
    assert response.status_code == 404
    body = response.json()
    assert body["data"] is None
    assert body["error"]["code"] == "NOT_FOUND"
    assert "messageSk" in body["error"]


def test_malformed_source_id_returns_400_without_filesystem_effects() -> None:
    response = client.get("/v1/sources/1bad%20id")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_FORMAT"


def test_status_filter() -> None:
    blocked = _list_entries(params="?status=blocked")
    assert {entry["id"] for entry in blocked} == {
        "tradeRegistrations",
        "streets",
        "healthcareFacilities",
        "schoolsDirectory",
        "courtDecisions",
    }


def test_coverage_filter() -> None:
    partial = _list_entries(params="?coverage=partial")
    assert {entry["id"] for entry in partial} == {"psc", "holidays", "procurementNotices", "euFunds"}


def test_query_filter_matches_name_source_or_id() -> None:
    results = _list_entries(params="?q=ted%20search%20api")
    assert {entry["id"] for entry in results} == {"procurementNotices"}


def test_invalid_filter_values_return_400() -> None:
    assert client.get("/v1/sources?status=nope").status_code == 400
    assert client.get("/v1/sources?coverage=nope").status_code == 400
    assert client.get("/v1/sources?q=%20").status_code == 400


def test_openapi_contains_typed_source_models() -> None:
    schema = client.get("/openapi.json").json()
    assert "PublicSourceEntry" in schema["components"]["schemas"]
    assert "SourceListResponse" in schema["components"]["schemas"]
    assert "SourceDetailResponse" in schema["components"]["schemas"]
    list_op = schema["paths"]["/v1/sources"]["get"]
    assert list_op["tags"] == ["sources"]
