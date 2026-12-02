#!/usr/bin/env python3
"""Analyze pinned Register adries CSVs offline. Writes no files and emits no address rows."""

import argparse
import csv
import hashlib
import json
import re
import sys
import tracemalloc
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from time import perf_counter
from timeit import timeit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

RESEARCH = ROOT / "docs" / "research"
PROFILE = "register-adries-psc-csv-v1"
CC0 = "http://publications.europa.eu/resource/authority/licence/CC0"
RIGHTS = {key: CC0 for key in ("authorsWorkType", "originalDatabaseType", "databaseProtectedBySpecialRightsType")}
REGIONS = {
    "Bratislavský": "SK010", "Trnavský": "SK021", "Trenčiansky": "SK022", "Nitriansky": "SK023",
    "Žilinský": "SK031", "Banskobystrický": "SK032", "Prešovský": "SK041", "Košický": "SK042",
}
ADDRESS_HEADER = "IDENTIFIKATOR KRAJ OKRES OBEC CAST_OBCE ULICA SUPISNE_CISLO ORIENTACNE_CISLO_CELE PSC ADRBOD_X ADRBOD_Y".split()
COMMON_HEADER = "_id changeId changedAt databaseOperation objectId versionId createdReason validFrom validTo effectiveDate codelistCode".split()
COUNTY_HEADER = COMMON_HEADER + "countyCode countyName regionIdentifier".split()
TOWN_HEADER = COMMON_HEADER + "municipalityCode municipalityName countyIdentifier status cityIdentifier".split()
POSTAL = re.compile(r"[0-9]{3} ?[0-9]{2}\Z")
MULTIPLE = re.compile(r"(?<![0-9])[0-9]{3} ?[0-9]{2}(?![0-9])")
# Already reviewed historical evidence probes. No split/expansion of composite postal labels.
PROBES = {
    "kolonia": ("07642", "Kolónia"), "nizneValice": ("98252", "Nižné Valice"),
    "luky": ("93052", "Lúky"), "kamennyVrch": ("99201", "Kamenný Vrch"),
}
MAX_AGGREGATES = 50_000


class AnalysisError(ValueError):
    """Fixed, non-row-level error message safe to print."""


def require(condition, message):
    if not condition:
        raise AnalysisError(message)


def read_json(path):
    return json.loads(path.read_bytes())


def normalize_psc(text):
    text = text.strip(" \t")
    if not text:
        return "missingPsc", None
    if POSTAL.fullmatch(text) and text.replace(" ", "") != "00000":
        return "wellFormedPsc", text.replace(" ", "")
    return ("ambiguousPsc" if len(MULTIPLE.findall(text)) > 1 else "malformedPsc"), None


def manifest_files(manifest, directory, *, include_nationwide=True):
    require(manifest.get("profile") == PROFILE, "unknown acquisition profile")
    assets = manifest["files"]
    selected = {entry["scope"]: entry for entry in assets}
    expected = set(REGIONS) | {"nationwide", "municipality", "district", "municipality-documentation", "district-documentation"}
    require(len(selected) == len(assets) and set(selected) == expected, "missing, duplicate or unexpected distributions")
    for field in ("distributionUri", "url", "filename"):
        require(len({entry[field] for entry in assets}) == len(assets), "duplicate distribution identity or file")
    directory = directory.resolve()
    for scope, entry in selected.items():
        if scope == "nationwide" and not include_nationwide:
            continue
        name = entry["filename"]
        require(re.fullmatch(r"[a-zA-Z0-9_.-]+", name) and name not in {".", ".."}, "unsafe input filename")
        file = (directory / name).resolve()
        require(file.parent == directory and file.is_file(), "missing or non-local input file")
        require(entry["rights"] == RIGHTS and entry["rightsReview"] == "CATALOGUE_CC0_NO_FILE_CONFLICT_OBSERVED"
                and entry["licenceUrl"] == "https://creativecommons.org/publicdomain/zero/1.0/"
                and entry["termsUri"] and entry["archiveMembers"] == [], "distribution rights or format not reviewed")
        require(entry["distributionUri"].startswith(entry["datasetUri"] + "/resource/")
                and re.fullmatch(r"https://data\.slovensko\.sk/download\?id=[0-9a-f-]{36}", entry["url"]),
                "unrecognized distribution identity or URL")
        if scope in REGIONS or scope == "nationwide":
            expected_month = "2026-04" if scope in {"nationwide", "Trenčiansky"} else "2026-08"
            require(entry["filenameMonthTag"] == expected_month, "file month tag drift: review a new profile")
        require(file.stat().st_size == entry["bytes"] and entry["bytes"] > 0, "input size mismatch")
        with file.open("rb") as handle:
            require(hashlib.file_digest(handle, "sha256").hexdigest() == entry["sha256"], "input hash mismatch")
        selected[scope] = file
    return selected


def csv_rows(file, header, delimiter):
    try:
        with file.open(encoding="utf-8-sig", errors="strict", newline="") as handle:
            reader = csv.reader(handle, delimiter=delimiter, strict=True)
            require(next(reader, None) == header, "unexpected CSV header")
            for row in reader:
                require(len(row) == len(header), "unexpected CSV width")
                yield row
    except (UnicodeError, csv.Error):
        raise ValueError("CSV decoding or quoting failed") from None


def load_geography(data):
    def index(kind):
        rows = read_json(data / f"{kind}.json")[kind]
        indexed = {row["code"]: row for row in rows}
        require(len(rows) == len(indexed) and all(isinstance(code, str) for code in indexed), "duplicate or invalid geography code")
        return indexed

    regions, districts, towns = (index(kind) for kind in ("regions", "districts", "municipalities"))
    require(set(REGIONS.values()) == set(regions), "unexpected geography regions")
    for label, code in REGIONS.items():
        require(regions[code]["name"] == f"{label} kraj", "region label conflicts with geography")
    require(all(row["regionCode"] in regions for row in districts.values()), "invalid district parent")
    require(all(row["districtCode"] in districts
                and districts[row["districtCode"]]["regionCode"] == row["regionCode"] for row in towns.values()),
            "invalid municipality parent")
    return districts, towns


def date_contains(row, day, through):
    # Companion administrative validity, not postal assignment validity.
    start, end = (datetime.fromisoformat(row[column]).date() for column in ("validFrom", "validTo"))
    require(start <= end, "reversed administrative interval")
    require(not (day < start <= through or day <= end < through), "companion geography changes within the reviewed month window")
    return start <= day <= end


def companion_index(files, districts, towns, day, through):
    """Use explicit RA parent object IDs and equality of entire classifier keys.

    The documented ŠÚ SR LSUJ2 form is official LSUJ1 + six-digit note. Build
    exact reference keys *from reviewed geography*, never split an RA code to
    guess its identity or parent. LSUJ1's compatibility suffix is decimal in
    OpenSK and hexadecimal in the official classifier (reviewed 0.23.17).
    """
    official = {code[:5] + format(int(code[5:]), "X"): code for code in districts}
    require(len(official) == len(districts), "ambiguous LSUJ1 compatibility code")
    published_code = {public: raw for raw, public in official.items()}
    full_keys = {}
    for code, row in towns.items():
        raw = published_code[row["districtCode"]]
        full_keys[(raw, code)] = raw + code
    ids_by_key = {key: code for (_, code), key in full_keys.items()}
    county = defaultdict(set)
    for cells in csv_rows(files["district"], COUNTY_HEADER, ","):
        row = dict(zip(COUNTY_HEADER, cells, strict=True))
        require(row["codelistCode"] == "CL000024", "unexpected district namespace")
        if date_contains(row, day, through) and row["countyCode"] in official:
            target = districts[official[row["countyCode"]]]
            require(row["countyName"] == target["name"], "companion district label conflict")
            county[row["objectId"]].add(row["countyCode"])

    # Exact tuple as published by one authority, not a match to a similar name
    # from a second provider. Source and companion are not certified coeval.
    index = defaultdict(set)
    labels = defaultdict(set)
    status = defaultdict(set)
    counts = Counter()
    for cells in csv_rows(files["municipality"], TOWN_HEADER, ","):
        row = dict(zip(TOWN_HEADER, cells, strict=True))
        require(row["codelistCode"] == "CL000025", "unexpected municipality namespace")
        require(row["status"] in {"MUNICIPALITY", "CITY", "CITY_DISTRICT", "MILITARY_DISTRICT"}, "unexpected municipality status")
        if not date_contains(row, day, through):
            counts["inactiveAtReferenceDay"] += 1
            continue
        parents = county.get(row["countyIdentifier"], set())
        target = ids_by_key.get(row["municipalityCode"])
        for parent in parents:
            district = districts[official[parent]]
            name = row["municipalityName"]
            context = (district["regionCode"], district["name"])
            labels[name].add(context)
            verified = target if full_keys.get((parent, target)) == row["municipalityCode"] else None
            index[(*context, name)].add(verified)
        if not parents or not target or not any(full_keys.get((parent, target)) == row["municipalityCode"] for parent in parents):
            counts["unverifiedCompanionRows"] += 1
        elif len(parents) != 1:
            counts["ambiguousCompanionRows"] += 1
            for parent in parents:
                district = districts[official[parent]]
                index[(district["regionCode"], district["name"], row["municipalityName"])].add(None)
        else:
            status[target].add(row["status"])
            counts["codedCompanionRows"] += 1
    return index, labels, status, counts


def resolve(geo, district, name, index, labels):
    matches = index.get((geo, district, name), set())
    if len(matches) > 1:
        return "ambiguousIdentity", None
    if matches == {None}:
        return "unverifiedCodeOrParent", None
    if matches:
        return "codedCandidate", next(iter(matches))
    contexts = labels.get(name, set())
    if any(code == geo for code, _ in contexts):
        return "districtContextConflict", None
    if contexts:
        return "regionContextConflict", None
    return "unmatchedAdministrativeLabel", None


def scan(files, scopes, crosswalk):
    index, labels, _, _ = crosswalk
    by_region = defaultdict(Counter)
    raw_codes = set()
    raw_occurrences = set()
    candidates = Counter()
    # Keep one building key per pair at most; discard it after finding a second.
    first_building, multiple_buildings = {}, set()
    probes = defaultdict(set)
    seen = {}
    for scope in scopes:
        count = 0
        for _, region, district, town, part, _, building, _, value, _, _ in csv_rows(files[scope], ADDRESS_HEADER, ";"):
            require(region in REGIONS and scope in {region, "nationwide"}, "row outside distribution geography")
            count += 1
            stats = by_region[region]
            stats["sourceRows"] += 1
            classification, postal = normalize_psc(value)
            stats[classification] += 1
            key = (REGIONS[region], district, town)
            if key not in seen:
                seen[key] = resolve(*key, index, labels)
                require(len(seen) <= MAX_AGGREGATES, "administrative cardinality limit exceeded")
            result, target = seen[key]
            stats[result] += 1
            if postal is None:
                continue
            raw_codes.add(postal)
            raw_occurrences.add((postal, *key))
            require(len(raw_occurrences) <= MAX_AGGREGATES, "postal occurrence cardinality limit exceeded")
            if target is not None:
                pair = (postal, target)
                candidates[pair] += 1
                if building and pair not in multiple_buildings:
                    token = (part, building)
                    if first_building.setdefault(pair, token) != token:
                        multiple_buildings.add(pair)
                        del first_building[pair]
            for probe, (code, label) in PROBES.items():
                if postal == code and (town == label or part == label):
                    probes[probe].add((key[0], target))
        require(count > 0, "empty distribution")
    require(set(by_region) == set(REGIONS), "incomplete geographic distribution coverage")
    return by_region, raw_codes, raw_occurrences, candidates, multiple_buildings, probes, seen


def delta(candidate, baseline):
    return {"candidate": len(candidate), "baseline": len(baseline), "exact": len(candidate & baseline),
            "additional": len(candidate - baseline), "missing": len(baseline - candidate)}


def historical_codes(raw_codes, candidates):
    def section(filename, heading):
        text = (RESEARCH / filename).read_text(encoding="utf-8").split(heading, 1)[1]
        return [line.split("|")[1:-1] for line in text.split("\n## ", 1)[0].splitlines()
                if line.startswith("| ")]

    early = section("portalvs-psc-successor-diagnostics.md", "## A. All 82")
    street = section("portalvs-psc-successor-diagnostics.md", "## B. All 122")
    later = section("psc-administrative-mapping-diagnostics.md", "## A. All 42")
    incomplete = section("psc-administrative-mapping-diagnostics.md", "## B. All 63")
    mapped_codes = {psc for psc, _ in candidates}
    report = {}
    for key, rows, expected in (
        ("originalUnresolvedPairs", [set(MULTIPLE.findall(row[3])) for row in early], 82),
        ("laterTargetRows", [set(MULTIPLE.findall(row[0])) for row in later], 42),
        ("streetOnlyCodes", [set(MULTIPLE.findall(row[0])) for row in street], 122),
        ("incompleteStreetOnlyCodes", [set(MULTIPLE.findall(row[0])) for row in incomplete], 63),
    ):
        rows = [{psc.replace(" ", "") for psc in codes} for codes in rows if codes]
        require(len(rows) == expected, "historical diagnostic table has changed")
        report[key] = {"baseline": expected, "allCodesObserved": sum(codes <= raw_codes for codes in rows),
                       "allCodesHaveCodedCandidate": sum(codes <= mapped_codes for codes in rows),
                       "historicalCodesNotObserved": sorted(set.union(*rows) - raw_codes)}
    return report


def serialize(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def projection(pairs, towns):
    return [{"psc": psc, "municipalityCode": code, "districtCode": towns[code]["districtCode"],
             "regionCode": towns[code]["regionCode"]} for psc, code in sorted(pairs)]


def validate_and_index(raw, towns):
    rows = json.loads(raw)
    index = defaultdict(list)
    previous = None
    for row in rows:
        require(set(row) == {"psc", "municipalityCode", "districtCode", "regionCode"}, "unexpected projection fields")
        pair = (row["psc"], row["municipalityCode"])
        require(re.fullmatch(r"[0-9]{5}", pair[0]) and (previous is None or pair > previous), "invalid or duplicate occurrence key")
        town = towns.get(pair[1])
        require(town and all(row[k] == town[k] for k in ("districtCode", "regionCode")), "invalid projected geography")
        index[pair[0]].append(row)
        previous = pair
    return index


def summary(result, crosswalk, towns, production):
    regions, codes, raw_pairs, pairs, multiple_buildings, probes, seen = result
    _, _, statuses, companion_counts = crosswalk
    baseline_codes = {row["psc"] for row in production}
    baseline_pairs = {(row["psc"], row["municipalityCode"]) for row in production if row["municipalityCode"] in towns}
    mapped = {code for _, code in pairs}
    mapped_psc = {psc for psc, _ in pairs}
    counters = ("sourceRows", "wellFormedPsc", "missingPsc", "malformedPsc", "ambiguousPsc", "codedCandidate",
                "ambiguousIdentity", "unverifiedCodeOrParent", "districtContextConflict", "regionContextConflict",
                "unmatchedAdministrativeLabel")
    by_region = {region: {**{key: stats[key] for key in counters}, "uniquePsc": len({p[0] for p in raw_pairs if p[1] == REGIONS[region]}),
                          "codedCandidatePairs": sum(towns[code]["regionCode"] == REGIONS[region] for _, code in pairs)}
                 for region, stats in regions.items()}
    return {
        "regions": by_region, "rawUniquePsc": len(codes), "unmappedOnlyPsc": len(codes - mapped_psc),
        "rawLabelOccurrences": len(raw_pairs), "rawAdministrativeTuples": len(seen),
        "administrativeTupleResults": dict(Counter(outcome for outcome, _ in seen.values())),
        "codedCandidatePairs": len(pairs), "representedMunicipalities": len(mapped), "geographyDenominator": len(towns),
        "representedDistricts": len({towns[code]["districtCode"] for code in mapped}),
        "productionCodesObserved": delta(codes, baseline_codes),
        "productionCodesWithCodedCandidate": delta(mapped_psc, baseline_codes),
        "productionCodedAssociations": delta(set(pairs), baseline_pairs),
        "productionCodesNotObserved": sorted(baseline_codes - codes), "observedCodesNotInProduction": sorted(codes - baseline_codes),
        "companionRows": dict(companion_counts),
        "boroughs": {region: {"represented": sum("CITY_DISTRICT" in statuses[code] and towns[code]["regionCode"] == region for code in mapped),
                              "associations": sum("CITY_DISTRICT" in statuses[code] and towns[code]["regionCode"] == region for _, code in pairs)}
                     for region in ("SK010", "SK042")},
        "militaryUnits": {code: sum(pair[1] == code for pair in pairs) for code in sorted(towns)
                          if "MILITARY_DISTRICT" in statuses[code]},
        "singleSourceRowPairs": sum(count == 1 for count in pairs.values()),
        "pairsWithoutTwoObservedBuildingKeys": len(pairs) - len(multiple_buildings),
        "historical": historical_codes(codes, pairs),
        "exactLabelProbes": {key: {"regions": sorted({region for region, _ in probes[key]}),
                                  "candidateCodes": sorted({code for _, code in probes[key] if code})} for key in PROBES},
    }


def load_legacy_baseline(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == "db9cd5c2d833cec0d199f4a7199f9c13f77346572bbd1507503ce01774b0dc24",
            "historical comparison requires the exact frozen legacy snapshot")
    return [match for key, group in json.loads(raw).items() if key != "metadata" for match in group["matches"]]


def analyze(manifest, directory, *, data=ROOT / "data", production=None):
    files = manifest_files(manifest, directory)
    districts, towns = load_geography(data)
    require(production is not None, "explicit historical baseline required")
    # Filename month tags only. Fail if companion intervals change anywhere
    # within the comparison window, but don't infer a certified source as-of.
    def run(scopes, start, end):
        crosswalk = companion_index(files, districts, towns, date.fromisoformat(start), date.fromisoformat(end))
        return scan(files, scopes, crosswalk), crosswalk

    regional, regional_join = run(sorted(REGIONS), "2026-04-01", "2026-08-31")
    national, national_join = run(["nationwide"], "2026-04-01", "2026-04-30")
    raw = serialize(projection(regional[3], towns)).encode("utf-8")
    validate_and_index(raw, towns)
    report = {
        "profile": PROFILE, "productionWrites": False, "candidateOnly": True,
        "deliveryPostAvailable": False, "assignmentValidityAvailable": False, "nationalPostalCompleteness": None,
        "sourceAddressAsOf": None, "successorRawComparison": None,
        "regional": summary(regional, regional_join, towns, production),
        "nationwide": summary(national, national_join, towns, production),
        "regionalComparedToNationwide": {"codes": delta(regional[1], national[1]),
                                         "codedPairs": delta(set(regional[3]), set(national[3]))},
        "regionalProjectionJsonBytes": len(raw),
    }
    return report, raw, towns


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=RESEARCH / "register-adries-psc-acquisition.json")
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--legacy-baseline", type=Path, required=True, help="Exact 0.23.18-era PortalVS copy, comparison only")
    parser.add_argument("--benchmark", action="store_true", help="Emit timings and peak traced Python heap on stderr")
    args = parser.parse_args(argv)
    try:
        manifest = read_json(args.manifest)
        start = perf_counter()
        if args.benchmark:
            tracemalloc.start()
        report, raw, towns = analyze(manifest, args.input_dir, production=load_legacy_baseline(args.legacy_baseline))
        elapsed = perf_counter() - start
        if args.benchmark:
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            index = validate_and_index(raw, towns)
            key = next(iter(index), None)
            print(serialize({"tracedAnalysisSeconds": elapsed, "peakPythonHeapBytes": peak,
                             "coldParseValidateAndIndexMs": min(timeit(lambda: validate_and_index(raw, towns), number=1) for _ in range(5)) * 1000,
                             "warmLookupMicroseconds": timeit(lambda: index.get(key), number=100_000) * 10}), file=sys.stderr, end="")
        print(serialize(report), end="")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        # Do not echo arbitrary manifest/input contents, data values or raw rows.
        reason = str(error) if isinstance(error, AnalysisError) else type(error).__name__
        print(f"Register adries analysis stopped: {reason}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
