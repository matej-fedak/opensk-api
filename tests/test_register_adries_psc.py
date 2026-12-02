import csv
import hashlib
import json
from datetime import date

import pytest

from scripts import analyze_register_adries_psc as ra
from scripts import import_register_adries_psc as importer


def write_rows(path, header, rows, sep=","):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, delimiter=sep)
        writer.writerow(header)
        writer.writerows(rows)


def row(region, town="Žltá Lúka", psc="012 34", house="PRIVATE-HOUSE", district="Okres"):
    return ["PRIVATE-POINT", region, district, town, "PRIVATE-PART", "PRIVATE-STREET", house, "17", psc, "PRIVATE-X", "PRIVATE-Y"]


@pytest.fixture
def capture(tmp_path):
    data = tmp_path / "geography"
    data.mkdir()
    regions, districts, towns, county_rows, town_rows, national, entries = [], [], [], [], [], [], []

    def entry(scope, path):
        idx = len(entries)
        entries.append({"scope": scope, "filename": path.name, "bytes": path.stat().st_size,
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "datasetUri": "urn:fixture",
                        "distributionUri": f"urn:fixture/resource/{idx}", "termsUri": f"urn:fixture/terms/{idx}",
                        "url": f"https://data.slovensko.sk/download?id=00000000-0000-0000-0000-{idx:012}",
                        "rights": ra.RIGHTS.copy(), "licenceUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
                        "rightsReview": "CATALOGUE_CC0_NO_FILE_CONFLICT_OBSERVED", "archiveMembers": [],
                        "filenameMonthTag": "2026-04" if scope in {"nationwide", "Trenčiansky"} else "2026-08"})

    for i, (label, region) in enumerate(ra.REGIONS.items()):
        dc, mc = region + "1", f"{i:06}"
        regions.append({"code": region, "name": f"{label} kraj"})
        districts.append({"code": dc, "name": "Okres", "regionCode": region})
        towns.append({"code": mc, "name": "A different display label", "districtCode": dc, "regionCode": region})
        common = ["1", "None", "None", "INSERT", str(i), "1", "CREATE", "2000-01-01", "3000-12-31", "2000-01-01"]
        county_rows.append([*common, "CL000024", dc, "Okres", str(i)])
        town_rows.append([*common, "CL000025", dc + mc, "Žltá Lúka", str(i), "CITY_DISTRICT", "None"])
        rows = [row(label), row(label), row(label, house="OTHER-HOUSE"), row(label, psc=""), row(label, psc="1234"),
                row(label, psc="12345/54321"), row(label, town="Neznáma", psc="23456")]
        national.extend(rows)
        path = tmp_path / f"region-{i}.csv"
        write_rows(path, ra.ADDRESS_HEADER, rows, ";")
        entry(label, path)
    for key, items in [("regions", regions), ("districts", districts), ("municipalities", towns)]:
        (data / f"{key}.json").write_text(json.dumps({key: items}), encoding="utf-8")
    for key, hdr, rows, sep in [("nationwide", ra.ADDRESS_HEADER, national, ";"), ("district", ra.COUNTY_HEADER, county_rows, ","),
                                ("municipality", ra.TOWN_HEADER, town_rows, ",")]:
        path = tmp_path / f"{key}.csv"
        write_rows(path, hdr, rows, sep)
        entry(key, path)
    for key in ("district-documentation", "municipality-documentation"):
        path = tmp_path / f"{key}.html"
        path.write_text("Synthetic documentation", encoding="utf-8")
        entry(key, path)
    return {"profile": ra.PROFILE, "files": entries}, tmp_path, data


@pytest.mark.parametrize(("value", "expected"), [
    ("  012 34\t", ("wellFormedPsc", "01234")), ("01234", ("wellFormedPsc", "01234")),
    ("", ("missingPsc", None)), ("1234", ("malformedPsc", None)), ("00000", ("malformedPsc", None)),
    ("１２３４５", ("malformedPsc", None)), ("1 2345", ("malformedPsc", None)),
    ("12345/54321", ("ambiguousPsc", None)),
])
def test_postal_normalization(value, expected):
    assert ra.normalize_psc(value) == expected


def test_deterministic_minimized_projection_and_honest_coverage(capture):
    manifest, local, data = capture
    baseline = [{"psc": "11111", "municipalityCode": "000000"}, {"psc": "01234", "municipalityCode": "000000"}]
    report, raw, towns = ra.analyze(manifest, local, data=data, production=baseline)
    manifest["files"].reverse()
    assert ra.analyze(manifest, local, data=data, production=baseline)[:2] == (report, raw)
    assert b"PRIVATE" not in raw + ra.serialize(report).encode()
    assert report["nationalPostalCompleteness"] is None and not report["deliveryPostAvailable"]
    regional = report["regional"]
    assert regional["codedCandidatePairs"] == 8 and regional["rawUniquePsc"] == 2 and regional["unmappedOnlyPsc"] == 1
    assert regional["boroughs"]["SK010"] == {"represented": 1, "associations": 1}
    assert regional["productionCodedAssociations"] == {"exact": 1, "additional": 7, "missing": 1, "candidate": 8, "baseline": 2}
    assert regional["pairsWithoutTwoObservedBuildingKeys"] == 0
    assert regional["regions"]["Žilinský"]["ambiguousPsc"] == 1
    assert json.loads(raw)[0] == {"municipalityCode": "000000", "psc": "01234", "districtCode": "SK0101", "regionCode": "SK010"}
    assert len(ra.validate_and_index(raw, towns)["01234"]) == 8


@pytest.mark.parametrize(("fault", "message"), [
    ("hash", "hash mismatch"), ("missing", "missing, duplicate"), ("duplicate", "missing, duplicate"),
    ("rights", "not reviewed"), ("month", "month tag drift"),
])
def test_manifest_gate(capture, fault, message):
    manifest, local, _ = capture
    item = manifest["files"][0]
    if fault == "hash":
        item["sha256"] = "0" * 64
    elif fault == "missing":
        manifest["files"].pop()
    elif fault == "duplicate":
        manifest["files"].append(item)
    elif fault == "rights":
        item["rights"]["originalDatabaseType"] = "unknown"
    else:
        item["filenameMonthTag"] = "2027-01"
    with pytest.raises(ValueError, match=message):
        ra.manifest_files(manifest, local)


@pytest.mark.parametrize(("payload", "message"), [(b"H1,H2\nX,Y\n", "header"), (b"H\n\xff\n", "decoding"), (b"H\nA,B\n", "width")])
def test_schema_drift_and_encoding(tmp_path, payload, message):
    path = tmp_path / "malformed.csv"
    path.write_bytes(payload)
    with pytest.raises(ValueError, match=message):
        list(ra.csv_rows(path, ["H"], ","))


def test_explicit_parent_conflict_and_no_name_fallback(capture):
    manifest, local, data = capture
    files = ra.manifest_files(manifest, local)
    districts, towns = ra.load_geography(data)
    path = files["municipality"]
    rows = list(ra.csv_rows(path, ra.TOWN_HEADER, ","))
    rows[0][13] = "1"  # Identifies the second district despite the first district's full key.
    write_rows(path, ra.TOWN_HEADER, rows)
    begin, end = date(2026, 4, 1), date(2026, 8, 31)
    index, labels, _, counts = ra.companion_index(files, districts, towns, begin, end)
    assert counts["unverifiedCompanionRows"] == 1
    assert ra.resolve("SK010", "Okres", "Žltá Lúka", index, labels) == ("regionContextConflict", None)
    assert ra.resolve("SK021", "Okres", "Žltá Lúka", index, labels) == ("ambiguousIdentity", None)
    assert ra.resolve("SK021", "inexact", "Žltá Lúka", index, labels) == ("districtContextConflict", None)
    assert ra.resolve("SK021", "Okres", "Zlta Luka", index, labels) == ("unmatchedAdministrativeLabel", None)
    rows[0][7] = "2026-06-01"
    write_rows(path, ra.TOWN_HEADER, rows)
    with pytest.raises(ValueError, match="within the reviewed month window"):
        ra.companion_index(files, districts, towns, begin, end)


def test_regional_identity_is_checked_against_contents(capture):
    manifest, local, data = capture
    files = ra.manifest_files(manifest, local)
    write_rows(files["Bratislavský"], ra.ADDRESS_HEADER, [row("Trnavský")], ";")
    districts, towns = ra.load_geography(data)
    day = date(2026, 4, 1)
    with pytest.raises(ValueError, match="outside distribution geography"):
        ra.scan(files, sorted(ra.REGIONS), ra.companion_index(files, districts, towns, day, day))


def test_cli_has_no_production_write_path(capture, monkeypatch, capsys):
    manifest, local, data = capture
    path = local / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    before = {p.name: p.read_bytes() for p in (ra.ROOT / "data").glob("*.json")}
    analyze = ra.analyze
    monkeypatch.setattr(ra, "analyze", lambda m, d, production: analyze(m, d, data=data, production=production))
    monkeypatch.setattr(ra, "load_legacy_baseline", lambda _: [])
    args = ["--input-dir", str(local), "--manifest", str(path), "--legacy-baseline", str(path)]
    assert ra.main(args) == 0
    assert json.loads(capsys.readouterr().out)["productionWrites"] is False
    with pytest.raises(SystemExit) as exc:
        ra.main([*args, "--write-production"])
    assert exc.value.code == 2
    assert before == {p.name: p.read_bytes() for p in (ra.ROOT / "data").glob("*.json")}


def test_production_manifest_and_canonical_inputs(capture, monkeypatch):
    manifest, local, data = capture
    # Keep one well-formed string code per region, plus benign blank rows.
    for item in manifest["files"]:
        if item["scope"] not in ra.REGIONS:
            continue
        file = local / item["filename"]
        write_rows(file, ra.ADDRESS_HEADER, [row(item["scope"]), row(item["scope"]), row(item["scope"], psc="")], ";")
        item.update(bytes=file.stat().st_size, sha256=importer.digest(file.read_bytes()))
    (local / "nationwide.csv").unlink()  # deliberately not a production dependency
    path = local / "manifest.json"
    path.write_text(ra.serialize(manifest), encoding="utf-8")
    monkeypatch.setattr(importer, "REVIEWED_MANIFEST_SHA", importer.digest(importer.canonical_bytes(path)))
    monkeypatch.setattr(importer, "REVIEWED_GEOGRAPHY", {
        key: importer.digest(importer.canonical_bytes(data / f"{key}.json")) for key in importer.REVIEWED_GEOGRAPHY})
    monkeypatch.setattr(importer, "REVIEWED_PAIR_COUNT", 8)
    monkeypatch.setattr(importer, "EXCLUDED", {("01234", "000000")})
    for item in manifest["files"]:
        item["acquiredAt"] = "2026-12-01T00:00:00Z"
    path.write_text(ra.serialize(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="exact reviewed capture"):
        importer.generate(local, data, path)
    monkeypatch.setattr(importer, "REVIEWED_MANIFEST_SHA", importer.digest(importer.canonical_bytes(path)))
    candidate = importer.generate(local, data, path)
    assert candidate == importer.generate(local, data, path)
    assert len(candidate["metadata"]["regionalDistributions"]) == 8
    assert len(candidate["psc"]) == 7 and all(r["psc"] == "01234" for r in candidate["psc"])
    assert all(r["municipalityCode"] != "000000" for r in candidate["psc"])
    assert b"PRIVATE" not in ra.serialize(candidate).encode()
    modified = {**candidate, "psc": [dict(r) for r in candidate["psc"][:-1]]}
    modified["psc"][0]["districtCode"] = "changed-for-diff"
    diff = importer.compare(modified, candidate)
    assert diff["pairs"]["missing"] == diff["changedGeography"] == 1
    production = data / "psc.json"
    production.write_bytes(b"existing")
    importer.stage_snapshot(candidate, data)
    assert ra.read_json(data / "generated/register-adries-psc/psc.json") == candidate
    with pytest.raises(ValueError, match="stage already exists"):
        importer.stage_snapshot(modified, data)
    assert production.read_bytes() == b"existing"
    first = next(item for item in manifest["files"] if item["scope"] in ra.REGIONS)
    raw = local / first["filename"]
    raw.write_bytes(raw.read_bytes().replace(b"PRIVATE", b"BROKEN!"))
    with pytest.raises(ValueError, match="hash mismatch"):
        importer.generate(local, data, path)
    assert production.read_bytes() == b"existing"


def test_production_manifest_and_snapshot_provenance_match():
    manifest = importer.canonical_bytes(importer.MANIFEST)
    snapshot = ra.read_json(ra.ROOT / "data/psc.json")
    assert importer.digest(manifest) == importer.REVIEWED_MANIFEST_SHA == snapshot["metadata"]["manifestSha256"]
    assert set(snapshot) == {"metadata", "psc"}
    assert all(set(r) == {"psc", "municipalityCode", "districtCode", "regionCode"} for r in snapshot["psc"])
    expected = [entry["sha256"] for entry in json.loads(manifest)["files"] if entry["scope"] in ra.REGIONS]
    assert [entry["sha256"] for entry in snapshot["metadata"]["regionalDistributions"]] == expected
