"""0.23.15 reply, ownership, acquisition-gate and frozen-production guards."""

import hashlib
import json
from pathlib import Path

from fastapi.testclient import TestClient

from main import app
from schemas.common import PHONE_AREAS_LAST_UPDATED, PSC_LAST_UPDATED


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESEARCH = ROOT / "docs" / "research"
client = TestClient(app)


def _registry() -> dict[str, object]:
    return json.loads((DATA / "sources.json").read_text(encoding="utf-8"))


def test_telecom_reply_is_scoped_and_publicly_verified() -> None:
    internal = _registry()["phoneAreas"]
    assert internal["licenceStatus"].startswith("verified 2026-11-02")
    assert internal["riskLevel"] == "low"
    assert internal["lastChecked"] == "2026-11-02"
    assert "requested OpenSK use scope" in internal["redistributionStatus"]
    assert "commercial downstream use" in internal["redistributionStatus"]
    assert "no formal licence name" in internal["licence"]

    public = client.get("/v1/sources/phoneAreas").json()["data"]
    assert public["status"] == "production"
    assert public["coverage"] == "complete"
    assert public["licence"] == {
        "status": "verified",
        "name": "Direct institutional reuse clarification (regulator reply, 2026-11-02); no formal licence named",
        "termsUrl": internal["sourceUrl"],
    }
    assert public["lastUpdated"] == PHONE_AREAS_LAST_UPDATED == "2026-09-15"
    assert public["lastChecked"] == "2026-11-02"
    assert "Zdroj: Úrad pre reguláciu" in public["attribution"]
    assert "not mandatory wording" in public["attribution"]
    assert len(public["limitations"]) == 3
    assert not {"notes", "nextAction", "riskLevel", "redistributionStatus"} & public.keys()


def test_telecom_resolution_does_not_refresh_or_rehash_production() -> None:
    payload = json.loads((DATA / "phone_areas.json").read_text(encoding="utf-8"))
    assert len(payload["phoneAreas"]) == 2922
    assert sum(row["municipalityCode"] is not None for row in payload["phoneAreas"]) == 2919
    assert sum(row["municipalityCode"] is None for row in payload["phoneAreas"]) == 3
    assert payload["metadata"]["lastUpdated"] == PHONE_AREAS_LAST_UPDATED == "2026-09-15"
    # The XLS digest is byte-exact. The converted CSV uses Git-style LF
    # normalization so the freeze guard is stable on Windows/Linux checkouts.
    # They identify retained repository bytes, not the historical acquisition
    # event. Neither the workbook nor its converted CSV was changed.
    expected = {
        "teleoff-phone-areas-30.xls": "380025e006ddba17b062538cb347bda88a559137c95c09ec0b4cb528d6b468e2",
        "teleoff-phone-areas-30.csv": "ebd9834bcf3f109b675874240fe20e146f54fd08ea5c4fedbc9a5851cf660639",
    }
    for name, digest in expected.items():
        raw = (DATA / "raw" / name).read_bytes()
        if name.endswith(".csv"):
            raw = raw.replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest


def test_only_independently_rebuilt_geography_gets_reuse_upgrade() -> None:
    registry = _registry()
    for source_id, confirmed_classifier, matched in (
        ("districts", "LSUJ1 / 0024", "79/79"),
        ("municipalities", "LSUJ2 / 0025", "2927/2927"),
    ):
        internal = registry[source_id]
        assert internal["licenceStatus"].startswith("verified for the reviewed")
        assert internal["termsUrl"] == "https://creativecommons.org/licenses/by/4.0/"
        assert internal["sourceUrl"] == "https://zber.statistics.sk/metaudaje/ciselniky"
        assert confirmed_classifier in internal["sourceName"]
        assert matched in internal["notes"] and "No PortalVS-derived fields" in internal["notes"]
        assert "not an individual grant" in internal["notes"]
        assert internal["lastChecked"] == "2026-11-27"
        public = client.get(f"/v1/sources/{source_id}").json()["data"]
        assert public["licence"]["status"] == "verified"
        assert public["lastUpdated"] == "2026-11-27"
        assert "normalized" in public["attribution"]
        assert "not operated or endorsed" in " ".join(public["limitations"])

    psc = registry["psc"]
    assert psc["licenceStatus"].startswith("verified")
    assert psc["riskLevel"] == "low"
    assert psc["coverage"] == "partial"
    assert "PortalVS" not in json.dumps(psc)
    assert "Register adries" in psc["sourceName"]
    public_psc = client.get("/v1/sources/psc").json()["data"]
    assert public_psc["licence"]["status"] == "verified"
    assert public_psc["lastUpdated"] == PSC_LAST_UPDATED == "2026-12-01"
    assert "CC BY 4.0" in public_psc["attribution"]


def test_geography_verdict_is_single_and_acquisition_gate_is_explicit() -> None:
    text = (RESEARCH / "source-ownership-resolution.md").read_text(encoding="utf-8")
    banner, text = text.split("<!-- BEGIN PRESERVED 0.23.15 RECORD -->", 1)
    assert "Historical 0.23.15 record" in banner
    assert "CLASSIFIER_SPECIFIC_APPLICABILITY_PENDING" in banner
    assert "NO_GO_SUSR_GEOGRAPHY_REPLACEMENT" in text
    assert "SUSR_GEOGRAPHY_FULL_REPLACEMENT" not in text
    assert "SUSR_GEOGRAPHY_PARTIAL_REPLACEMENT" not in text
    assert "MANUAL_SOURCE_FILES_REQUIRED" in text
    assert "SUSR_REUSE_VERIFIED" in text
    for identifier in ("CL000024", "CL000025", "0024", "0025"):
        assert identifier in text
    for mapping in ("SK031A", "SK042B", "SK03110", "SK04211"):
        assert mapping in text
    assert "REPLY_RECEIVED_REDIRECTED_TO_SOURCE_OWNER" in text
    assert "PORTALVS_REUSE_APPROVED" in text  # present only in an explicit no-claim sentence
    assert "No `PORTALVS_REUSE_APPROVED` claim is made" in " ".join(text.split())


def test_psc_source_owner_request_preserves_historical_dispatch() -> None:
    text = (RESEARCH / "slovenska-posta-psc-outreach.md").read_text(encoding="utf-8")
    normalized = " ".join(text.split())
    assert "SENT_AWAITING_REPLY (2026-11-05)" in text
    assert "maintainer manually sent this clarification request on **2026-11-05**" in normalized
    assert "reply is pending" in normalized
    assert "No permission is inferred from preparing or sending this request" in normalized
    for verdict in (
        "PSC_RIGHTS_PENDING", "NO_GO_SUCCESSOR_PSC", "MAPPING_PARTIAL",
        "CONTRACT_CLARIFICATION_REQUIRED", "NO_SOURCE_READY",
    ):
        assert verdict in text
    assert "zakaznickyservis@slposta.sk" in text
    assert "https://www.posta.sk/psc" in text
    assert "The agent did not send correspondence" in text
    assert "retains no Message-ID, delivery confirmation or receipt" in normalized
    assert "13,700-row" in text


def test_historical_source_owner_dispatches_are_preserved() -> None:
    paths = (
        RESEARCH / "source-licence-outreach.md",
        RESEARCH / "source-ownership-resolution.md",
        RESEARCH / "source-verification-evidence.md",
    )
    for path in paths:
        text = " ".join(path.read_text(encoding="utf-8").split())
        assert "SENT_AWAITING_REPLY" in text, path
        assert "2026-11-05" in text, path
        assert "Slovenská pošta" in text, path
        assert "ŠÚ SR" in text, path
        assert "NO_GO_SUSR_GEOGRAPHY_REPLACEMENT" in text, path
        assert "MANUAL_SOURCE_FILES_REQUIRED" in text, path
        assert "NO_GO_SUCCESSOR_PSC" in text, path
        assert "maintainer" in text.lower() and "manually sent" in text.lower(), path
        assert "permission is inferred" in text or "permission inferred" in text, path


def test_current_docs_distinguish_postal_reply_from_permission_and_geography_migration() -> None:
    for path in (ROOT / "docs/source-compliance.md", ROOT / "docs/roadmap.md"):
        text = path.read_text(encoding="utf-8")
        assert "2026-12-01" in text and "Register adries" in text, path
        assert "REGISTER_ADRIES_PSC_PRODUCTION" in text and "NO_GO_SUCCESSOR_PSC" in text, path
        assert "susr-geography-production-rights.md" in text and "0.23.17" in text, path
    outreach = (RESEARCH / "source-licence-outreach.md").read_text(encoding="utf-8")
    assert "REPLY_RECEIVED_ALTERNATIVE_SOURCE_RECOMMENDED" in outreach
    assert "not approval for the OpenSK public API" in outreach


def test_geography_outbound_scope_does_not_reopen_research_or_add_a_gate() -> None:
    # These are explicitly historical 0.23.15 dispatch assertions, not current
    # claims that no geography reply has arrived or that exact-file reuse cleared.
    text = (RESEARCH / "source-ownership-resolution.md").read_text(encoding="utf-8")
    text = " ".join(text.split("<!-- BEGIN PRESERVED 0.23.15 RECORD -->", 1)[1].split())
    for scope in (
        "exact authoritative municipality and district classifiers",
        "CC BY 4.0 applicability", "local storage", "CSV/XML → JSON",
        "public API redistribution", "commercial downstream reuse",
        "attribution", "allowed acquisition method", "identifier stability",
        "municipality → district/region relationships", "city parts and military units",
    ):
        assert scope in text
    assert "Neither institution has replied to these new requests" in text
    assert "No Message-ID, delivery confirmation or receipt is retained" in text
    assert "do not invalidate the classifier, terms or provenance research" in text
    assert "do not add a reply-waiting technical blocker" in text
