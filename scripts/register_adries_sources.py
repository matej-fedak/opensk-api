#!/usr/bin/env python3
"""Read pinned Register adries CSVs for the offline PSC importer."""

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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
    candidates = set()
    seen = {}
    for scope in scopes:
        count = 0
        for _, region, district, town, _, _, _, _, value, _, _ in csv_rows(files[scope], ADDRESS_HEADER, ";"):
            require(region in REGIONS and scope == region, "row outside distribution geography")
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
            if postal is not None and target is not None:
                candidates.add((postal, target))
                require(len(candidates) <= MAX_AGGREGATES, "postal occurrence cardinality limit exceeded")
        require(count > 0, "empty distribution")
    require(set(by_region) == set(REGIONS), "incomplete geographic distribution coverage")
    return by_region, candidates, seen


def delta(candidate, baseline):
    return {"candidate": len(candidate), "baseline": len(baseline), "exact": len(candidate & baseline),
            "additional": len(candidate - baseline), "missing": len(baseline - candidate)}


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
