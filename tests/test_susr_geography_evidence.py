"""Milestone-wide frozen surface and honest missing-evidence guards."""

from collections import Counter
import hashlib
import json
import os
import re
import socket
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from main import app
from schemas.common import DISTRICTS_LAST_UPDATED, MUNICIPALITIES_LAST_UPDATED, PSC_LAST_UPDATED
from scripts import reconcile_susr_geography as tool
from scripts.audit_openapi_contract import digest as record_digest
from scripts.import_susr_geography import project_pair, run_import


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs/research"
MANIFEST = json.loads((RESEARCH / "susr-geography-acquisition.json").read_text(encoding="utf-8"))


def test_non_geography_datasets_are_frozen():
    expected = MANIFEST["baseline"]["productionSha256GitLf"]
    changed = {"sources.json", "districts.json", "municipalities.json", "psc.json"}
    actual = {path.name: hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
              for path in (ROOT / "data").glob("*.json") if path.name not in changed}
    assert len(actual) == 11
    assert actual == {name: digest for name, digest in expected.items() if name not in changed}
    assert DISTRICTS_LAST_UPDATED == MUNICIPALITIES_LAST_UPDATED == "2026-11-27"
    assert PSC_LAST_UPDATED == "2026-12-01"


def test_exact_operation_inventory_namespace_and_envelope_unchanged():
    operations = sorted([[method.upper(), path, operation["operationId"]]
                         for path, item in app.openapi()["paths"].items()
                         for method, operation in item.items() if method == "get"])
    expected = json.loads((ROOT / "tests/fixtures/public-operations.json").read_text())
    assert operations == sorted(expected)
    assert len(operations) == 42
    assert hashlib.sha256(json.dumps(operations, separators=(",", ":")).encode()).hexdigest() == MANIFEST["baseline"]["operationInventorySha256"]
    assert all(path == "/" or path.startswith("/v1/") for _, path, _ in operations)
    client = TestClient(app)
    for url in ("/", "/v1/health", "/v1/districts", "/v1/municipalities?limit=1", "/v1/psc?limit=1", "/v1/sources"):
        response = client.get(url)
        assert response.status_code == 200
        assert response.json()["metadata"]["version"] == "v1"


def test_production_special_units_displays_and_compatibility_ids_preserved():
    districts = json.loads((ROOT / "data/districts.json").read_text(encoding="utf-8"))["districts"]
    municipalities = json.loads((ROOT / "data/municipalities.json").read_text(encoding="utf-8"))["municipalities"]
    assert len(districts) == 79 and len(municipalities) == 2927
    assert sum(bool(re.search(r" \(okres [^)]+\)$", row["name"])) for row in municipalities) == 205
    assert {public for _, public in tool.COMPATIBILITY.values()} <= {row["code"] for row in districts}
    assert sum(row["districtCode"] in {"SK0101", "SK0102", "SK0103", "SK0104", "SK0105"} for row in municipalities) == 17
    assert sum(row["districtCode"] in {"SK0422", "SK0423", "SK0424", "SK0425"} for row in municipalities) == 22
    assert {"500267", "518581", "518638", "504173", "504742"} <= {row["code"] for row in municipalities}


def test_manifest_pins_all_protected_datasets_and_exact_operation_inventory():
    baseline = MANIFEST["baseline"]
    protected = baseline["productionSha256GitLf"]
    assert set(protected) == {p.name for p in (ROOT / "data").glob("*.json")} - {"sources.json"}
    # Pin complete ordered public records against the pre-migration snapshots.
    for kind, expected in (
        ("districts", "2c4b83fd7d4ca87bb39a9b40ddcb225926bf5b831e248949ffb322140954a9f4"),
        ("municipalities", "78624a9646bbfce2e066fdbf8457d1818c56d13cc625a885a818fa6b24f316cd"),
    ):
        assert record_digest(json.loads((ROOT / "data" / f"{kind}.json").read_bytes())[kind]) == expected
    operations = sorted([method.upper(), path, entry["operationId"]]
                        for path, item in app.openapi()["paths"].items()
                        for method, entry in item.items() if method == "get")
    assert len(operations) == baseline["getOperations"] == 42
    raw = json.dumps(operations, separators=(",", ":")).encode()
    assert hashlib.sha256(raw).hexdigest() == baseline["operationInventorySha256"]


def test_absent_files_are_not_invented_source_evidence_or_a_final_verdict(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError("no network allowed")

    monkeypatch.setattr(socket.socket, "connect", denied)
    report = tool.run_reconciliation()
    assert report["acquisitionStatus"] == "MANUAL_SOURCE_FILES_REQUIRED"
    assert report["technicalVerdict"] is None
    assert report["sourceRows"] is None
    assert report["districtsReconciled"] is report["municipalitiesReconciled"] is None
    assert report["remainingPortalVSOnlyDependencies"] is None
    assert report["rightsVerdict"] == "RIGHTS_CONFIRMATION_PENDING"


def test_retained_capture_metadata_and_reconciliation_aggregates():
    assert MANIFEST["acquisitionStatus"] == "MANUAL_FILES_SUPPLIED"
    assert MANIFEST["sourceProfileStatus"] == "REVIEWED_MANUAL_FILES"
    assert MANIFEST["technicalVerdict"] == "SUSR_TECHNICAL_FULL_REPLACEMENT_READY"
    assert [(entry["classifierCode"], entry["bytes"], entry["rowCount"]) for entry in MANIFEST["files"]] == [
        ("0024", 16123, 81), ("0025", 564546, 2930)]
    for entry in MANIFEST["files"]:
        assert entry["manuallyAcquired"] is True
        assert (entry["manuallyAcquiredAt"], entry["timePrecision"], entry["downloadUrl"]) == ("2026-11-27", "day", None)
        assert tuple(entry["headers"]) == tool.CATALOGUE_HEADERS
        assert entry["headerSha256"] == tool.header_hash(entry["headers"])
        assert entry["metadataDate"] == "2019-12-27"
    evidence = MANIFEST["reconciliation"]
    for kind, source, matched, extras in (("districts", 81, 79, 2), ("municipalities", 2930, 2927, 3)):
        assert evidence[kind] == {"sourceRows": source, "matched": matched, "sourceOnly": extras,
            "unmatched": 0, "conflicts": 0, "sourceTitleVsPublicDifferences": 79 if kind == "districts" else 205,
            "displayOnlyOpenSKChanges": 79 if kind == "districts" else 205, "nameOnlyDifferences": 0, "relationshipDifferences": 0}
    assert evidence["sourceOnlyCategories"] == {"FOREIGN_PSEUDO": 4, "INACTIVE": 1}
    assert evidence["districtCompatibilityIds"] == 12
    assert evidence["municipalityParentCompatibilityTransforms"] == 559
    assert evidence["remainingPortalVSOnlyDependencies"] == 0


def test_private_real_captures_reproduce_recorded_aggregates():
    districts = os.getenv("OPENSK_LSUJ1_CSV")
    municipalities = os.getenv("OPENSK_LSUJ2_CSV")
    if not districts and not municipalities:
        pytest.skip("exact private LSUJ captures not supplied to this test run")
    assert districts and municipalities, "use both private LSUJ capture variables"
    captures, observations = tool.load_capture(MANIFEST, {"0024": districts, "0025": municipalities})
    current = {kind: json.loads((ROOT / "data" / f"{kind}.json").read_bytes()) for kind in captures}
    pair, _ = project_pair(captures, observations, current)
    assert pair == current
    assert run_import(districts, municipalities)["productionWrites"] is False
    report = tool.reconcile(captures, {kind: payload[kind] for kind, payload in current.items()})
    assert report["technicalVerdict"] == MANIFEST["technicalVerdict"]
    evidence = MANIFEST["reconciliation"]
    special = Counter()
    for kind, dataset in report["datasets"].items():
        actual = {key: dataset[key] for key in evidence[kind].keys() - {"sourceOnly", "unmatched"}}
        actual.update(sourceOnly=len(dataset["sourceOnlyRows"]), unmatched=len(dataset["unmatchedProductionCodes"]))
        assert actual == evidence[kind]
        special.update(row["classification"] for row in dataset["sourceOnlyRows"])
    assert special == evidence["sourceOnlyCategories"]
    assert len(report["compatibilityMappings"]) == evidence["districtCompatibilityIds"]
    assert all(item["reproducedFromOfficialCode"] for item in report["compatibilityMappings"])
    assert report["municipalityParentCompatibilityTransforms"] == evidence["municipalityParentCompatibilityTransforms"]
    assert report["remainingPortalVSOnlyDependencies"] == evidence["remainingPortalVSOnlyDependencies"]
    assert report["specialUnitRetention"] == {"Bratislava boroughs": 17, "Košice boroughs": 22,
        "military units": {"500267": True, "518581": True, "518638": True}}
    assert all(item is not None and not item["differences"] for item in report["reviewedPresentationCodes"].values())


def test_reply_followup_and_rights_have_separate_honest_states():
    evidence = MANIFEST["sourceIdentityEvidence"]
    assert evidence["replyReceivedOn"] == "2026-11-20"
    assert evidence["state"] == "REPLY_RECEIVED_TECHNICAL_SOURCE_CONFIRMED_RIGHTS_ESCALATION_REQUIRED"
    assert evidence["followUp"]["sentOn"] == "2026-11-27"
    assert evidence["followUp"]["state"] == "SENT_AWAITING_REPLY"
    assert evidence["followUp"]["recipientUnit"] is None
    assert evidence["followUp"]["competentUnitRoutingConfirmed"] is False
    assert MANIFEST["classifierSpecificApplicability"] == "CLASSIFIER_SPECIFIC_APPLICABILITY_PENDING"
    assert MANIFEST["rightsVerdict"] == "RIGHTS_CONFIRMATION_PENDING"
    rights = (RESEARCH / "susr-geography-rights.md").read_text(encoding="utf-8")
    for token in ("2026-10-13", "GENERAL_SUSR_TERMS_SUPPORT_CC_BY_4_0", "excessively burdens", "third-party"):
        assert token in rights
    guide = (RESEARCH / "susr-geography-reconciliation.md").read_text(encoding="utf-8")
    assert all(f"| {number} |" in guide for number in range(1, 28))
    assert "Agent sent any email? | **NO**" in guide


def test_acquisition_manifest_does_not_contain_absolute_machine_paths():
    text = (RESEARCH / "susr-geography-acquisition.json").read_text(encoding="utf-8")
    assert not re.search(r"(?<![A-Za-z])[A-Za-z]:[\\/]", text)
    assert "localPath" not in text
