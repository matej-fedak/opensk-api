import json
import shutil
from pathlib import Path

import pytest

from scripts.check_referential_integrity import collect_errors
from scripts.import_utils import validate_datasets_before_write
from scripts.import_utils import load_dataset_records
from scripts.validate_datasets import (
    validate_all_datasets,
    validate_companies_dataset,
    validate_banks_dataset,
    validate_districts_dataset,
    validate_holidays_dataset,
    validate_municipalities_dataset,
    validate_phone_areas_dataset,
    validate_procurement_notices_dataset,
    validate_psc_dataset,
    validate_regions_dataset,
    validate_school_facility_counts_dataset,
    validate_sources_registry,
    validate_vehicle_registration_codes_dataset,
    validate_vat_registrations_dataset,
    validate_exchange_rates_dataset,
    validate_eu_funds_projects_dataset,
    validate_elections_dataset,
)


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PRODUCTION_DATASETS = {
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
    "vatRegistrations",
    "tradeRegistrations",
    "streets",
    "healthcareFacilities",
    "procurementNotices",
    "schoolsDirectory",
    "courtDecisions",
    "elections",
    "exchangeRates",
    "euFunds",
}
SOURCE_COMPLIANCE_FIELDS = {"licenceStatus", "redistributionStatus", "termsUrl", "attribution", "riskLevel", "nextAction"}
ALLOWED_RISK_LEVELS = {"low", "medium", "high", "pending"}


@pytest.mark.parametrize("validator", [
    validate_sources_registry, validate_banks_dataset, validate_holidays_dataset,
    validate_regions_dataset, validate_districts_dataset, validate_municipalities_dataset,
    validate_psc_dataset, validate_phone_areas_dataset,
    validate_vehicle_registration_codes_dataset, validate_school_facility_counts_dataset,
    validate_procurement_notices_dataset, validate_companies_dataset,
    validate_vat_registrations_dataset, validate_exchange_rates_dataset,
    validate_eu_funds_projects_dataset, validate_elections_dataset,
])
@pytest.mark.parametrize("raw", ["[]", "42", "null", '"text"', "false"])
def test_validators_reject_non_object_json_roots(tmp_path, validator, raw):
    source = tmp_path / "dataset.json"
    source.write_text(raw, encoding="utf-8")
    report = validator(source)
    assert not report.ok
    assert any(issue.path == "root" for issue in report.errors)


@pytest.mark.parametrize("matches,count,expected", [([], 1, 1), ([42], 1, 1),
                                                    ([], False, 1), ([], 0, 0)])
def test_psc_matches_are_validated_once_without_crashing(tmp_path, matches, count, expected):
    for collection in ("regions", "districts", "municipalities"):
        (tmp_path / f"{collection}.json").write_text(json.dumps({collection: []}), encoding="utf-8")
    source = tmp_path / "psc.json"
    source.write_text(json.dumps({"81101": {"psc": "81101", "country": "Slovakia",
                                              "matches": matches, "matchCount": count}}), encoding="utf-8")
    report = validate_psc_dataset(source)
    assert len(report.errors) == expected


def _copy_dataset_dir(target_dir: Path) -> None:
    for source in DATA_DIR.glob("*.json"):
        shutil.copy2(source, target_dir / source.name)


def _copy_dataset_dir_without_companies(target_dir: Path) -> None:
    for source in DATA_DIR.glob("*.json"):
        if source.name == "companies.json":
            continue
        shutil.copy2(source, target_dir / source.name)


def _write_psc_dataset(target_dir: Path, payload: dict[str, object]) -> None:
    (target_dir / "psc.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_companies_dataset(target_dir: Path, payload: dict[str, object]) -> None:
    (target_dir / "companies.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_dataset_files_parse_as_valid_json() -> None:
    reports = validate_all_datasets()

    assert len(reports) == 15
    assert all(report.record_count > 0 for report in reports)
    assert all(report.ok for report in reports)


def test_sources_registry_has_required_dataset_entries() -> None:
    report = validate_sources_registry()

    assert report.ok
    assert report.record_count == len(PRODUCTION_DATASETS)


def test_sources_registry_has_compliance_fields_for_each_dataset() -> None:
    payload = json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))

    assert set(payload) == PRODUCTION_DATASETS
    for dataset_name, entry in payload.items():
        missing_fields = SOURCE_COMPLIANCE_FIELDS - set(entry)
        assert not missing_fields, f"{dataset_name} missing compliance fields: {sorted(missing_fields)}"
        for field_name in SOURCE_COMPLIANCE_FIELDS:
            assert isinstance(entry[field_name], str)
            assert entry[field_name].strip()
        assert entry["riskLevel"] in ALLOWED_RISK_LEVELS


def test_source_registry_compliance_warnings_do_not_fail_validation(tmp_path: Path) -> None:
    payload = json.loads((DATA_DIR / "sources.json").read_bytes())
    payload["regions"]["licenceStatus"] = "pending review"
    payload["regions"]["redistributionStatus"] = "pending review"
    path = tmp_path / "sources.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    report = validate_sources_registry(path)

    assert report.ok
    assert report.warnings
    assert any("licenceStatus is pending" in issue.message for issue in report.warnings)
    assert any("redistributionStatus is pending" in issue.message for issue in report.warnings)
    assert any("riskLevel is high" in issue.message or "riskLevel is pending" in issue.message for issue in report.warnings)


def test_validate_all_datasets_skips_missing_companies_dataset(tmp_path: Path) -> None:
    _copy_dataset_dir_without_companies(tmp_path)

    reports = validate_all_datasets(tmp_path)

    assert all(report.dataset != "companies" for report in reports)


def test_regions_complete_dataset_has_eight_regions() -> None:
    report = validate_regions_dataset()

    assert report.ok
    assert report.record_count == 8


def test_bank_codes_are_unique_and_valid() -> None:
    report = validate_banks_dataset()

    assert report.ok
    assert report.record_count == 30
    # The NBS bank-specific reply resolves reuse; v225 record validation is
    # unchanged and must not manufacture the old pending-licence warning.
    assert not report.warnings


def test_holidays_dataset_is_valid() -> None:
    report = validate_holidays_dataset()

    assert report.ok
    assert report.record_count > 0
    assert report.warnings


def test_phone_areas_dataset_is_valid() -> None:
    report = validate_phone_areas_dataset()

    assert report.ok
    assert report.record_count == 2922
    # The requested reuse scope is resolved by the 2026-11-02 regulator reply;
    # existing unmatched rows and byte-frozen embedded metadata remain unchanged.
    assert not report.warnings


def test_phone_area_references_are_valid() -> None:
    phone_areas = load_dataset_records("phoneAreas", DATA_DIR / "phone_areas.json")
    municipalities = {record["code"]: record for record in load_dataset_records("municipalities", DATA_DIR / "municipalities.json")}
    districts = {record["code"] for record in load_dataset_records("districts", DATA_DIR / "districts.json")}
    regions = {record["code"] for record in load_dataset_records("regions", DATA_DIR / "regions.json")}

    assert len({json.dumps(record, ensure_ascii=False, sort_keys=True) for record in phone_areas}) == len(phone_areas)
    assert len({record["code"] for record in phone_areas}) >= 5
    linked_records = [record for record in phone_areas if record.get("municipalityCode")]
    assert len(linked_records) == 2919
    for record in linked_records:
        municipality = municipalities[record["municipalityCode"]]
        assert record["districtCode"] == municipality["districtCode"]
        assert record["regionCode"] == municipality["regionCode"]
        assert record["districtCode"] in districts
        assert record["regionCode"] in regions


def test_vehicle_registration_codes_dataset_is_valid() -> None:
    report = validate_vehicle_registration_codes_dataset()

    assert report.ok
    assert report.record_count == 93
    assert not report.warnings


def test_vehicle_registration_code_references_are_valid() -> None:
    records = load_dataset_records("vehicleRegistrationCodes", DATA_DIR / "vehicle_registration_codes.json")
    districts = {record["code"]: record for record in load_dataset_records("districts", DATA_DIR / "districts.json")}
    regions = {record["code"] for record in load_dataset_records("regions", DATA_DIR / "regions.json")}

    assert len({record["code"] for record in records}) == 93
    assert all(record["status"] == "legacy" for record in records)
    assert all("not reliable for current plate lookup" in record["notes"] for record in records)
    assert sum(1 for record in records if record.get("districtCode")) == 84
    assert sum(1 for record in records if record.get("regionCode")) == 93
    assert all(record["regionCode"] in regions for record in records if record.get("regionCode"))
    for record in records:
        district_code = record.get("districtCode")
        if district_code:
            assert district_code in districts
            assert districts[district_code]["regionCode"] == record["regionCode"]


def test_school_facility_counts_dataset_is_valid() -> None:
    report = validate_school_facility_counts_dataset()

    assert report.ok
    assert report.record_count == 1227
    assert not report.warnings


def test_school_facility_counts_references_are_valid() -> None:
    records = load_dataset_records("schoolFacilityCounts", DATA_DIR / "school_facility_counts.json")
    districts = {record["code"]: record for record in load_dataset_records("districts", DATA_DIR / "districts.json")}
    regions = {record["code"] for record in load_dataset_records("regions", DATA_DIR / "regions.json")}

    assert len({json.dumps(record, ensure_ascii=False, sort_keys=True) for record in records}) == len(records)
    assert all(isinstance(record["organizationalUnitCount"], int) and record["organizationalUnitCount"] >= 0 for record in records)
    assert sum(record["organizationalUnitCount"] for record in records) == 7026
    assert sum(1 for record in records if record.get("regionCode")) == 1227
    assert sum(1 for record in records if record.get("districtCode")) == 1227
    assert all(record["regionCode"] in regions for record in records)
    for record in records:
        district_code = record.get("districtCode")
        assert district_code in districts
        assert districts[district_code]["regionCode"] == record["regionCode"]


def test_school_facility_counts_do_not_include_institution_or_person_fields() -> None:
    payload = json.loads((DATA_DIR / "school_facility_counts.json").read_text(encoding="utf-8"))
    records = payload["schoolFacilityCounts"]

    forbidden = ["schoolCode", "schoolName", "address", "director", "staff", "pupil", "email", "phone"]
    assert all(field not in record for record in records for field in forbidden)


def test_procurement_notices_dataset_is_valid_partial_ted_snapshot() -> None:
    report = validate_procurement_notices_dataset()

    assert report.ok
    assert report.record_count == 100
    assert report.warnings


def test_procurement_notices_are_partial_and_privacy_scoped() -> None:
    payload = json.loads((DATA_DIR / "procurement_notices.json").read_text(encoding="utf-8"))
    records = payload["procurementNotices"]

    assert payload["metadata"]["complete"] is False
    assert payload["metadata"]["coverage"] == "partial"
    assert payload["metadata"]["coverageDecision"] == "TED_PARTIAL"
    assert payload["metadata"]["acquisitionDecision"] == "PRODUCTION_IMPORT_APPROVED"
    assert payload["metadata"]["totalNoticesAtSource"] == 74693
    assert len(records) == 100
    assert len({record["id"] for record in records}) == 100
    assert all(record["buyerCountry"] == "SK" for record in records)
    assert all(record["sourceUrl"].startswith("https://ted.europa.eu/") for record in records)
    assert all(record["regionCode"] is None for record in records)
    assert all(record["districtCode"] is None for record in records)
    assert all(record["municipalityCode"] is None for record in records)

    forbidden = ["contact", "contactPerson", "email", "phone", "telephone", "fax", "street", "address", "winner", "tenderer", "subcontractor", "beneficialOwner", "person"]
    assert all(field not in record for record in records for field in forbidden)


def test_district_region_codes_reference_existing_regions() -> None:
    report = validate_districts_dataset()
    districts = load_dataset_records("districts", DATA_DIR / "districts.json")
    regions = {region["code"] for region in load_dataset_records("regions", DATA_DIR / "regions.json")}

    assert report.ok
    assert report.record_count == 79
    assert len(districts) == 79
    assert len({district["code"] for district in districts}) == 79
    assert all(district["regionCode"] in regions for district in districts)
    assert not report.warnings


def test_municipality_references_are_valid() -> None:
    report = validate_municipalities_dataset()

    assert report.ok
    assert report.record_count == 2927
    assert not report.warnings


def test_municipalities_have_complete_district_mappings() -> None:
    regions = {region["code"] for region in load_dataset_records("regions", DATA_DIR / "regions.json")}
    districts = {district["code"]: district for district in load_dataset_records("districts", DATA_DIR / "districts.json")}
    municipalities = load_dataset_records("municipalities", DATA_DIR / "municipalities.json")

    municipality_codes = [municipality["code"] for municipality in municipalities]
    district_coverage = sum(1 for municipality in municipalities if municipality.get("districtCode"))

    assert len(municipalities) == 2927
    assert {"503681", "507814", "528595"}.issubset(municipality_codes)
    assert len(municipality_codes) == len(set(municipality_codes))
    assert district_coverage == len(municipalities)
    assert all(municipality["regionCode"] in regions for municipality in municipalities)
    assert all(municipality["districtCode"] in districts for municipality in municipalities)
    assert all(districts[municipality["districtCode"]]["regionCode"] == municipality["regionCode"] for municipality in municipalities)


def test_psc_district_code_coverage_is_complete() -> None:
    psc_payload = json.loads((DATA_DIR / "psc.json").read_text(encoding="utf-8"))
    records = psc_payload["psc"]
    assert records
    assert sum(1 for record in records if record.get("districtCode")) == len(records)
    assert len(records) == 3258


def test_psc_records_have_unique_codes_and_valid_geography_references() -> None:
    report = validate_psc_dataset()

    assert report.ok
    assert report.record_count > 0
    assert report.warnings


def test_companies_dataset_is_optional_but_validated_when_present(tmp_path: Path) -> None:
    _copy_dataset_dir(tmp_path)
    _write_companies_dataset(
        tmp_path,
        {
            "metadata": {"source": "unit-test", "lastUpdated": "2026-06-03"},
            "companies": [
                {
                    "ico": "12345678",
                    "name": "Example, s.r.o.",
                    "establishedOn": "2020-01-01",
                    "terminatedOn": None,
                    "updatedAt": "2026-06-03",
                    "address": {"postalCode": "82101"},
                    "source": {"name": "unit-test"},
                }
            ],
        },
    )

    report = validate_companies_dataset(tmp_path / "companies.json")
    all_reports = validate_all_datasets(tmp_path)

    assert report.ok
    assert report.record_count == 1
    assert report.warnings
    assert any(item.dataset == "companies" for item in all_reports)


def test_companies_dataset_rejects_duplicate_icos_and_bad_date_order(tmp_path: Path) -> None:
    _write_companies_dataset(
        tmp_path,
        {
            "companies": [
                {
                    "ico": "12345678",
                    "name": "Alpha, s.r.o.",
                    "establishedOn": "2021-01-01",
                    "terminatedOn": "2020-12-31",
                    "updatedAt": "2026-06-03",
                    "address": {"postalCode": "82101"},
                    "source": {"name": "unit-test"},
                },
                {
                    "ico": "12345678",
                    "name": "Beta, s.r.o.",
                    "establishedOn": None,
                    "terminatedOn": None,
                    "updatedAt": None,
                    "address": {"postalCode": None},
                    "source": {"name": "unit-test"},
                },
            ]
        },
    )

    report = validate_companies_dataset(tmp_path / "companies.json")

    assert not report.ok
    assert any("duplicate IČO" in issue.message for issue in report.errors)
    assert any("terminatedOn must be on or after establishedOn" in issue.message for issue in report.errors)


def test_companies_dataset_rejects_forbidden_personal_fields(tmp_path: Path) -> None:
    _write_companies_dataset(
        tmp_path,
        {
            "companies": [
                {
                    "ico": "12345678",
                    "name": "Example, s.r.o.",
                    "establishedOn": "2020-01-01",
                    "terminatedOn": None,
                    "updatedAt": "2026-06-03",
                    "address": {"postalCode": "82101"},
                    "source": {"name": "unit-test"},
                    "owners": [{"name": "Hidden Person"}],
                    "residence": "Hidden Street 1",
                }
            ]
        },
    )

    report = validate_companies_dataset(tmp_path / "companies.json")

    assert not report.ok
    assert any("forbidden field 'owners'" in issue.message for issue in report.errors)
    assert any("forbidden field 'residence'" in issue.message for issue in report.errors)


def test_psc_dataset_accepts_expanded_model_and_multiple_matches(tmp_path: Path) -> None:
    _copy_dataset_dir(tmp_path)
    _write_psc_dataset(
        tmp_path,
        {
            "81101": {
                "psc": "81101",
                "city": "Bratislava",
                "municipality": "Bratislava - mestská časť Staré Mesto",
                "municipalityCode": "528595",
                "district": "Bratislava I",
                "districtCode": None,
                "region": "Bratislavský kraj",
                "regionCode": "SK010",
                "country": "Slovakia",
                "matchCount": 2,
                "matches": [
                    {
                        "psc": "81101",
                        "city": "Bratislava",
                        "municipality": "Bratislava - mestská časť Staré Mesto",
                        "municipalityCode": "528595",
                        "district": "Bratislava I",
                        "districtCode": None,
                        "region": "Bratislavský kraj",
                        "regionCode": "SK010",
                        "country": "Slovakia",
                        "deliveryPost": "Bratislava 1",
                        "validFrom": "2026-01-01",
                        "validTo": "2026-06-30",
                    },
                    {
                        "psc": "81101",
                        "city": "Bratislava",
                        "municipality": "Bratislava - mestská časť Staré Mesto",
                        "municipalityCode": "528595",
                        "district": "Bratislava I",
                        "districtCode": None,
                        "region": "Bratislavský kraj",
                        "regionCode": "SK010",
                        "country": "Slovakia",
                        "deliveryPost": "Bratislava 2",
                        "validFrom": "2026-07-01",
                        "validTo": "2026-12-31",
                    },
                ],
            }
        },
    )

    report = validate_psc_dataset(tmp_path / "psc.json")

    assert report.ok
    assert report.record_count == 1


def test_psc_dataset_rejects_exact_duplicates(tmp_path: Path) -> None:
    _copy_dataset_dir(tmp_path)
    _write_psc_dataset(
        tmp_path,
        {
            "81101": {
                "psc": "81101",
                "city": "Bratislava",
                "municipality": "Bratislava - mestská časť Staré Mesto",
                "municipalityCode": "528595",
                "district": "Bratislava I",
                "districtCode": None,
                "region": "Bratislavský kraj",
                "regionCode": "SK010",
                "country": "Slovakia",
                "matchCount": 2,
                "matches": [
                    {
                        "psc": "81101",
                        "city": "Bratislava",
                        "municipality": "Bratislava - mestská časť Staré Mesto",
                        "municipalityCode": "528595",
                        "district": "Bratislava I",
                        "districtCode": None,
                        "region": "Bratislavský kraj",
                        "regionCode": "SK010",
                        "country": "Slovakia",
                        "deliveryPost": "Bratislava 1",
                        "validFrom": "2026-01-01",
                        "validTo": "2026-06-30",
                    },
                    {
                        "psc": "81101",
                        "city": "Bratislava",
                        "municipality": "Bratislava - mestská časť Staré Mesto",
                        "municipalityCode": "528595",
                        "district": "Bratislava I",
                        "districtCode": None,
                        "region": "Bratislavský kraj",
                        "regionCode": "SK010",
                        "country": "Slovakia",
                        "deliveryPost": "Bratislava 1",
                        "validFrom": "2026-01-01",
                        "validTo": "2026-06-30",
                    },
                ],
            }
        },
    )

    report = validate_psc_dataset(tmp_path / "psc.json")

    assert not report.ok
    assert any("duplicate PSC record" in issue.message for issue in report.errors)


def test_psc_dataset_checks_valid_from_and_valid_to(tmp_path: Path) -> None:
    _copy_dataset_dir(tmp_path)
    _write_psc_dataset(
        tmp_path,
        {
            "81101": {
                "psc": "81101",
                "city": "Bratislava",
                "municipality": "Bratislava - mestská časť Staré Mesto",
                "municipalityCode": "528595",
                "district": "Bratislava I",
                "districtCode": None,
                "region": "Bratislavský kraj",
                "regionCode": "SK010",
                "country": "Slovakia",
                "matchCount": 1,
                "matches": [
                    {
                        "psc": "81101",
                        "city": "Bratislava",
                        "municipality": "Bratislava - mestská časť Staré Mesto",
                        "municipalityCode": "528595",
                        "district": "Bratislava I",
                        "districtCode": None,
                        "region": "Bratislavský kraj",
                        "regionCode": "SK010",
                        "country": "Slovakia",
                        "deliveryPost": "Bratislava 1",
                        "validFrom": "2026-06-30",
                        "validTo": "2026-01-01",
                    }
                ],
            }
        },
    )

    report = validate_psc_dataset(tmp_path / "psc.json")

    assert not report.ok
    assert any("validFrom must be on or before validTo" in issue.message for issue in report.errors)


def test_referential_integrity_script_reports_no_errors() -> None:
    assert collect_errors() == []


def test_dataset_preflight_refuses_bad_output(tmp_path: Path) -> None:
    _copy_dataset_dir(tmp_path)

    districts_path = tmp_path / "districts.json"
    payload = json.loads(districts_path.read_text(encoding="utf-8"))
    payload["districts"][0]["regionCode"] = "SK999"
    districts_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    assert collect_errors(tmp_path)

    with pytest.raises(ValueError, match="before write"):
        validate_datasets_before_write(tmp_path)
