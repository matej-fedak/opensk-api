#!/usr/bin/env python3
"""Rebuild the reviewed PSC snapshot locally; optionally stage, never promote in place."""

import argparse
import hashlib
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import analyze_register_adries_psc as ra

MANIFEST = ra.RESEARCH / "register-adries-psc-acquisition.json"
REVIEWED_MANIFEST_SHA = "4736531afa21060cd9b39bcfcd1a644b535702585e505b7d95918a86d873d664"
REVIEWED_GEOGRAPHY = {
    "regions": "7e7601e996909b63349e6d7862e16952fd87b642eebbb347c9df5acc1a8c6546",
    "districts": "3394c5be07b8628e360e067ee6f4f418e966bbe72c47a6408ace654dd0d49f49",
    "municipalities": "1874c31c197dd5ce6f49b7f32921ebc429350b970eb96e6826d70141655628a1",
}
PROFILE = "register-adries-psc-occurrences-v1"
REVIEWED_PAIR_COUNT = 3259
# Positive scope conflict: official postal evidence lists this code only as
# special-purpose P.O. box in the reviewed November capture. No value is copied.
EXCLUDED = {("04454", "599841")}


def canonical_bytes(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def generate(directory, data, manifest_path):
    ra.require(not directory.resolve().is_relative_to(ROOT), "raw capture must stay outside the repository")
    raw = canonical_bytes(manifest_path)
    ra.require(digest(raw) == REVIEWED_MANIFEST_SHA, "manifest is not the exact reviewed capture")
    manifest = json.loads(raw)
    for kind, expected in REVIEWED_GEOGRAPHY.items():
        ra.require(digest(canonical_bytes(data / f"{kind}.json")) == expected, "geography differs from the reviewed inputs")
    # The nationwide comparator is not a production input and need not be present.
    files = ra.manifest_files(manifest, directory, include_nationwide=False)
    districts, towns = ra.load_geography(data)
    crosswalk = ra.companion_index(files, districts, towns, date(2026, 4, 1), date(2026, 8, 31))
    regions, _, _, pairs, _, _, tuples = ra.scan(files, sorted(ra.REGIONS), crosswalk)
    ra.require(all(code for _, code in tuples.values()), "unresolved administrative identity")
    ra.require(not any(stats[key] for stats in regions.values() for key in ("malformedPsc", "ambiguousPsc")),
               "unreviewed malformed or ambiguous postal cell")
    ra.require(EXCLUDED <= pairs.keys() and len(pairs) == REVIEWED_PAIR_COUNT, "reviewed postal scope changed")
    occurrences = ra.projection(pairs.keys() - EXCLUDED, towns)
    ra.validate_and_index(ra.serialize(occurrences), towns)
    inputs = [entry for entry in manifest["files"] if entry["scope"] != "nationwide"]
    acquired = max(entry["acquiredAt"][:10] for entry in inputs)
    return {"metadata": {
        "profile": PROFILE, "source": "Ministerstvo vnútra SR — Register adries",
        "sourceUrl": "https://data.slovensko.sk/datasety/b27f57f1-7e76-45e0-8968-631f9176b2e9",
        "license": "CC0-1.0", "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
        "geography": "Štatistický úrad SR — LSUJ1 / 0024 and LSUJ2 / 0025; normalized by OpenSK under CC BY 4.0",
        "geographyLicenseUrl": "https://creativecommons.org/licenses/by/4.0/",
        "lastUpdated": acquired, "dataAsOf": None, "complete": False, "coverage": "partial",
        "manifestSha256": REVIEWED_MANIFEST_SHA,
        "regionalDistributions": [
            {key: entry[key] for key in ("scope", "distributionUri", "url", "sha256", "filenameMonthTag")}
            for entry in inputs if entry["scope"] in ra.REGIONS
        ],
        "transformation": "OpenSK aggregated territorial address occurrences to unique PSC–administrative municipality pairs; no endorsement implied.",
    }, "psc": occurrences}


def compare(payload, baseline):
    def keys(records):
        return {(row["psc"], row["municipalityCode"]) for row in records}

    records = baseline.get("psc")
    if records is None:
        return {"initialMigration": True, "candidatePairs": len(payload["psc"])}
    new, old = keys(payload["psc"]), keys(records)
    old_records = {(r["psc"], r["municipalityCode"]): r for r in records}
    new_records = {(r["psc"], r["municipalityCode"]): r for r in payload["psc"]}
    return {"codes": ra.delta({key[0] for key in new}, {key[0] for key in old}),
            "pairs": ra.delta(new, old),
            "addedPairs": sorted(new - old), "removedPairs": sorted(old - new),
            "changedGeography": sum(old_records[key] != new_records[key] for key in new & old)}


def stage_snapshot(payload, data):
    generated = data / "generated"
    ra.require(generated.resolve() == data.resolve() / "generated", "generated directory symlink is not supported")
    generated.mkdir(exist_ok=True)
    target = generated / "register-adries-psc"
    ra.require(not target.exists() and not target.is_symlink(), "stage already exists; move reviewed output aside")
    with tempfile.TemporaryDirectory(prefix=".register-adries-psc-", dir=generated) as temp:
        pending = Path(temp) / "snapshot"
        pending.mkdir()
        (pending / "psc.json").write_bytes(ra.serialize(payload).encode("utf-8"))
        pending.rename(target)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--manifest", default=MANIFEST, type=Path)
    parser.add_argument("--stage", action="store_true", help="Stage under data/generated; otherwise dry-run")
    args = parser.parse_args(argv)
    try:
        data = ROOT / "data"
        payload = generate(args.input_dir, data, args.manifest)
        report = compare(payload, ra.read_json(data / "psc.json"))
        if args.stage:
            stage_snapshot(payload, data)
        print(ra.serialize({"staged": args.stage, "productionWrites": False, "diff": report}), end="")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(str(error) if isinstance(error, ra.AnalysisError) else type(error).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
