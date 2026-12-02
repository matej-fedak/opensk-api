"""Curated projection of the internal source registry for the public API.

`data/sources.json` is a maintainer-facing registry containing workflow notes,
risk levels, next actions, and speculative wording. The public `/v1/sources`
surface exposes only a curated subset through deterministic mapping rules plus
per-id curated names, cadences, and limitations defined here. The registry
file itself is not served verbatim. See `docs/source-catalogue.md`.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

from schemas.common import (
    BANKS_LAST_UPDATED,
    DISTRICTS_LAST_UPDATED,
    EXCHANGE_RATES_LAST_UPDATED,
    EU_FUNDS_LAST_UPDATED,
    ELECTIONS_NRSR2023_LAST_UPDATED,
    HOLIDAYS_LAST_UPDATED,
    MUNICIPALITIES_LAST_UPDATED,
    PHONE_AREAS_LAST_UPDATED,
    PROCUREMENT_NOTICES_LAST_UPDATED,
    PSC_LAST_UPDATED,
    REGIONS_LAST_UPDATED,
    SCHOOL_FACILITY_COUNTS_LAST_UPDATED,
    VEHICLE_REGISTRATION_CODES_LAST_UPDATED,
)
from schemas.sources import PublicSourceEntry, SourceIdentity, SourceLicence


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SOURCES_FILE = DATA_DIR / "sources.json"

SOURCE_ID_PATTERN = r"[a-zA-Z][a-zA-Z0-9]*"

# Ids backed by a checked-in runtime dataset. Presence here means the dataset
# is served by the API; absence means the domain is research/blocked only.
_RUNTIME_DATASET_IDS = frozenset(
    {
        "regions",
        "districts",
        "municipalities",
        "psc",
        "banks",
        "holidays",
        "companies",
        "phoneAreas",
        "vehicleRegistrationCodes",
        "schoolFacilityCounts",
        "procurementNotices",
        "exchangeRates",
        "euFunds",
        "elections",
    }
)

# Public display names. API consumers should not have to read maintainer
# prose to understand what a domain contains.
_PUBLIC_NAMES: dict[str, str] = {
    "regions": "Regions",
    "districts": "Districts",
    "municipalities": "Municipalities",
    "psc": "Postal codes (PSC)",
    "banks": "Bank identification codes",
    "holidays": "Public holidays",
    "companies": "Companies and ICO lookup",
    "vatRegistrations": "VAT registrations",
    "tradeRegistrations": "Trade registrations (ZRSR)",
    "streets": "Streets and addresses",
    "healthcareFacilities": "Healthcare facilities",
    "procurementNotices": "Public procurement notices",
    "schoolsDirectory": "School directory (institution level)",
    "phoneAreas": "Telephone primary areas",
    "vehicleRegistrationCodes": "Vehicle registration district codes",
    "courtDecisions": "Court decisions",
    "elections": "Slovak election aggregate results",
    "exchangeRates": "EUR reference exchange rates",
    "schoolFacilityCounts": "School facility counts",
    "euFunds": "EU funds projects 2021-2027 (ITMS21+)",
}

_UPDATE_CADENCE: dict[str, str] = {
    "regions": "upstream release cycle; manual verification",
    "districts": "manual",
    "municipalities": "manual",
    "psc": "quarterly catalogue cadence; manually verified offline snapshot",
    "banks": "manual",
    "holidays": "annual",
    "companies": "manual",
    "vatRegistrations": "upstream daily",
    "tradeRegistrations": "unknown",
    "streets": "unknown",
    "healthcareFacilities": "unknown",
    "procurementNotices": "manual",
    "schoolsDirectory": "unknown",
    "phoneAreas": "manual",
    "vehicleRegistrationCodes": "static (historical)",
    "courtDecisions": "unknown",
    "elections": "manual official download only; historical correction review; no automated source downloads",
    "exchangeRates": "upstream every TARGET working day; manual offline snapshot refresh",
    "schoolFacilityCounts": "upstream semiannual; manual snapshot refresh",
    "euFunds": "manual offline complete-list snapshot; not live",
}

_LIMITATIONS: dict[str, list[str]] = {
    "regions": ["Eight Slovak NUTS3 codes only; OpenSK supplies the display names. Eurostat is not responsible for the adaptation."],
    "districts": ["Manual snapshot, not live. OpenSK normalized CSV to JSON, shortened district titles, converted compatibility IDs and derived region links; inactive and foreign pseudo rows are not served.",
                  "OpenSK is not operated or endorsed by ŠÚ SR. MIT covers the code, not the source data."],
    "municipalities": ["Manual snapshot, not live. OpenSK normalized CSV to JSON, derived parent links and disambiguated duplicate names; inactive and foreign pseudo rows are not served.",
                       "Bratislava and Košice use borough records. OpenSK is not operated or endorsed by ŠÚ SR. MIT covers code, not source data."],
    "psc": [
        "Territorial postal-code occurrences at registered addresses, not a delivery directory, live feed or address validation service.",
        "Eight regional exports, filename month tags April/August 2026; no certified assignment date. Absence is not postal invalidity.",
        "Aggregated by OpenSK; no address fields, delivery posts or assignment validity dates. ŠÚ SR administrative geography is CC BY 4.0, separately from the CC0 source.",
    ],
    "banks": [
        "Manually materialized NBS converter, not live; bank/IBAN response metadata exposes actual source version, effective/download dates and attribution.",
        "JSON is an OpenSK transformation, not the original NBS file; activeParty and activePartyMarker are OpenSK-derived from Payment system SIPS, not Akt. úč.",
        "MIT covers OpenSK code, not NBS data; downstream users must retain NBS attribution and source conditions.",
        "NBS does not guarantee completeness/content integrity or accept damages liability; commercial users should verify correctness.",
    ],
    "holidays": [
        "Verified statutory holiday calendar 2024-2030, generated offline from Act 241/1993; NBS corroborates 2026/2027, not all future years.",
        "Working holidays remain present; use isDayOfRest for holiday-related non-working status. Future years are subject to legislative change.",
        "Not a TARGET/NBS/bank settlement, employer, shop-opening or authority-hours calendar.",
    ],
    "companies": [
        "Four seed records only, not full RPO coverage or registry-authoritative legal status. Addresses are organizational contact addresses, not certified registered seats.",
        "Personal, stakeholder, and statutory-body fields are excluded.",
    ],
    "vatRegistrations": ["Blocked by a privacy gate; no runtime dataset is served."],
    "tradeRegistrations": ["No approved machine-readable source; no runtime dataset is served."],
    "streets": ["No approved machine-readable source; no runtime dataset is served."],
    "healthcareFacilities": ["No approved machine-readable source; no runtime dataset is served."],
    "procurementNotices": [
        "Includes only Slovak-buyer notices in the current 100-record TED snapshot.",
        "Not the national UVO procurement register.",
        "OpenSK normalization is not the authentic notice. Expansion was rejected: the privately acquired 68,926-notice corpus lacks a deterministic buyer privacy discriminator and is not served.",
    ],
    "schoolsDirectory": ["No approved institution-level source; only aggregate counts are served elsewhere."],
    "phoneAreas": [
        "Regulator reply received 2026-11-02 permits the requested OpenSK storage, JSON transformation, API redistribution, derived geography joins and commercial downstream scope; no formal licence name was supplied.",
        "Local materialized workbook snapshot, not live; three unmatched source municipality rows have no invented geography links.",
        "Attribution and transformation disclosure are retained; MIT covers code, not regulator data.",
    ],
    "vehicleRegistrationCodes": [
        "Historical legacy district codes only; not a current plate lookup.",
        "Does not decode full plates or identify vehicles or owners.",
    ],
    "courtDecisions": ["Reuse and privacy gates unresolved; no runtime dataset is served."],
    "elections": [
        "Complete only for the selected NRSR2023 unit-summary and national political-subject tables; not complete Slovak elections or live reporting.",
        "ŠÚ SR reply received 2026-10-30 confirms CC BY 4.0; MANUAL_OFFICIAL_DOWNLOAD_ONLY, automated website downloads remain prohibited.",
        "2927 election-native units (2926 domestic + 599999 Cudzina foreign), 25 national party results; no municipality-party cells, precinct, candidate or voter records; no PortalVS dependency.",
        "Small-area aggregates may permit contextual inference with external information; no anonymity or zero-risk claim.",
        "OpenSK is not an official ŠÚ SR service; modifications must be disclosed and no endorsement implied. MIT covers code, not election data.",
        "Prešov precinct 34 was excluded by State Commission decision; 6013/6014 configured precincts confirmed.",
    ],
    "exchangeRates": [
        "ECB EUR reference rates only; informational values, not live, tradable or settlement prices.",
        "Exact ECB publication dates only (TARGET working days); no weekend or fallback dates.",
        "Currency availability changes historically (legacy euro-area and suspended series are included).",
        "The snapshot is refreshed manually offline and can lag the latest ECB publication.",
    ],
    "schoolFacilityCounts": ["Aggregate counts valid as of 2025-09-15 only; not an institution-level school directory. Publisher states Creative Commons BY without a version."],
    "euFunds": [
        "ITMS21+ 2021-2027 project references only; not all EU funds in Slovakia; no ITMS2014+ history.",
        "Only positively reviewed legal-entity beneficiary projects; natural-person, ambiguous, unspecified, missing and unreviewed projects are excluded entirely.",
        "Project titles, descriptions, implementation dates, addresses and contacts omitted.",
        "Manually materialized snapshot can lag upstream; no payments, procurement, irregularities or debts surface.",
        "MIRRI SR source transformed/minimized by OpenSK, not an official representation. CC BY per national catalogue; version not separately identified.",
        "contractedTotal is the total contracted amount; currency is not independently established in the manual, so no EUR suffix is claimed.",
    ],
}

_LICENCE_NAMES: dict[str, str] = {
    "psc": "CC0-1.0 (Register adries); administrative geography CC BY 4.0",
    "districts": "CC-BY-4.0",
    "municipalities": "CC-BY-4.0",
    "banks": "NBS Terms of Use (attribution; transformation clarified by NBS)",
    "elections": "CC BY 4.0 (direct ŠÚ SR publisher reply, 2026-10-30)",
    "phoneAreas": "Direct institutional reuse clarification (regulator reply, 2026-11-02); no formal licence named",
    "exchangeRates": "ECB free-use permission (attribution required)",
    "regions": "Eurostat reuse policy",
    "procurementNotices": "TED notice reuse (Commission Decision 2011/833/EU)",
    "schoolFacilityCounts": "Creative Commons BY (version not specified)",
    "vatRegistrations": "CC0 per export page; CC 4.0 international per catalogue (discrepancy on file)",
    "holidays": "Independent factual projection of statutory rules (Act 185/2015 § 5)",
    "vehicleRegistrationCodes": "Statutory legal-text exclusion (Act 185/2015 § 5(b))",
    "euFunds": "CC BY per Slovak national catalogue (version not separately identified)",
}

_RUNTIME_LAST_UPDATED: dict[str, str] = {
    "regions": REGIONS_LAST_UPDATED,
    "districts": DISTRICTS_LAST_UPDATED,
    "municipalities": MUNICIPALITIES_LAST_UPDATED,
    "psc": PSC_LAST_UPDATED,
    "banks": BANKS_LAST_UPDATED,
    "holidays": HOLIDAYS_LAST_UPDATED,
    "phoneAreas": PHONE_AREAS_LAST_UPDATED,
    "vehicleRegistrationCodes": VEHICLE_REGISTRATION_CODES_LAST_UPDATED,
    "schoolFacilityCounts": SCHOOL_FACILITY_COUNTS_LAST_UPDATED,
    "procurementNotices": PROCUREMENT_NOTICES_LAST_UPDATED,
    "exchangeRates": EXCHANGE_RATES_LAST_UPDATED,
    "euFunds": EU_FUNDS_LAST_UPDATED,
    "elections": ELECTIONS_NRSR2023_LAST_UPDATED,
}

_COVERAGE_MAP = {"complete": "complete", "partial": "partial", "seed-backed": "seed", "unknown": None}


class SourceCatalogueInvalidFormatError(ValueError):
    pass


class SourceCatalogueNotFoundError(KeyError):
    pass


@lru_cache(maxsize=1)
def load_sources_registry() -> dict[str, object]:
    with SOURCES_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def _public_status(source_id: str, entry: dict[str, object]) -> str:
    if source_id in _RUNTIME_DATASET_IDS:
        if source_id == "companies":
            return "seed"
        if source_id == "vehicleRegistrationCodes":
            return "historical"
        return "production"
    redistribution = str(entry.get("redistributionStatus") or "").strip().lower()
    if redistribution.startswith("blocked"):
        return "blocked"
    return "research"


def _public_licence_status(entry: dict[str, object]) -> str:
    licence_status = str(entry.get("licenceStatus") or "").strip().lower()
    if licence_status.startswith("blocked"):
        return "blocked"
    if "pending" in licence_status:
        return "pending"
    if any(marker in licence_status for marker in ("identif", "listed", "retained")):
        return "identified"
    if "verified" in licence_status:
        return "verified"
    return "pending"


def _public_terms_url(entry: dict[str, object]) -> str | None:
    terms_url = entry.get("termsUrl")
    if isinstance(terms_url, str) and terms_url.startswith("http"):
        return terms_url
    return None


def project_source(source_id: str, entry: dict[str, object]) -> PublicSourceEntry:
    """Map one internal registry entry to its curated public projection."""

    registry_last_updated = entry.get("lastUpdated")
    last_updated = _RUNTIME_LAST_UPDATED.get(source_id)
    if last_updated is None and isinstance(registry_last_updated, str):
        last_updated = registry_last_updated

    last_checked = entry.get("lastChecked")

    return PublicSourceEntry(
        id=source_id,
        name=_PUBLIC_NAMES.get(source_id, source_id),
        status=_public_status(source_id, entry),  # type: ignore[arg-type]
        coverage=_COVERAGE_MAP.get(str(entry.get("coverage"))),  # type: ignore[arg-type]
        source=SourceIdentity(
            name=str(entry.get("sourceName") or source_id),
            url=str(entry.get("sourceUrl") or ""),
        ),
        licence=SourceLicence(
            status=_public_licence_status(entry),  # type: ignore[arg-type]
            name=_LICENCE_NAMES.get(source_id),
            termsUrl=_public_terms_url(entry),
        ),
        attribution=entry.get("attribution") if isinstance(entry.get("attribution"), str) else None,
        lastUpdated=last_updated,
        lastChecked=last_checked if isinstance(last_checked, str) else None,
        updateCadence=_UPDATE_CADENCE.get(source_id),
        limitations=list(_LIMITATIONS.get(source_id, [])),
    )


def list_sources(
    status: str | None = None,
    coverage: str | None = None,
    q: str | None = None,
) -> list[PublicSourceEntry]:
    registry = load_sources_registry()
    entries = [project_source(source_id, entry) for source_id, entry in registry.items() if isinstance(entry, dict)]

    if status is not None:
        entries = [entry for entry in entries if entry.status == status]
    if coverage is not None:
        entries = [entry for entry in entries if entry.coverage == coverage]
    if q is not None:
        needle = q.strip().casefold()
        entries = [entry for entry in entries
                   if needle in entry.name.casefold() or needle in entry.source.name.casefold() or needle in entry.id.casefold()]

    return entries


def validate_source_id(source_id: str) -> str:
    if not re.fullmatch(SOURCE_ID_PATTERN, source_id):
        raise SourceCatalogueInvalidFormatError(source_id)
    return source_id


def get_source(source_id: str) -> PublicSourceEntry:
    validate_source_id(source_id)
    registry = load_sources_registry()
    entry = registry.get(source_id)
    if not isinstance(entry, dict):
        raise SourceCatalogueNotFoundError(source_id)
    return project_source(source_id, entry)
