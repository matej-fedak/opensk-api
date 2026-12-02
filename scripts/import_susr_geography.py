#!/usr/bin/env python3
"""Build the reviewed LSUJ dataset pair offline; dry-run unless explicitly staged."""

import argparse
import csv
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.check_referential_integrity import check_staged_geography
from scripts.import_utils import validate_datasets_before_write
from scripts.reconcile_susr_geography import (
    CATALOGUE_PROFILE, MANIFEST, catalogue_candidates, load_capture, require,
)

PUBLISHER = "Štatistický úrad Slovenskej republiky"
LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"
# Scope of docs/research/susr-geography-production-rights.md. New exports require
# separate review, not merely replacing a checksum in the acquisition manifest.
REVIEWED_HASHES = {
    "0024": "8de949f0b3a5cf3981a4459bbf40c6ae93d3c890376e689054c8aa177f70a3fe",
    "0025": "ef5be6d9dccfdc24e2c0cf50790818344fe3118b3cf2763be5bae430b1a664bf",
}


def serialize(payload):
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
TRANSFORMATIONS = {
    "districts": "OpenSK normalized CSV to JSON, selected active domestic districts, shortened titles, converted compatibility IDs and derived region links.",
    "municipalities": "OpenSK normalized CSV to JSON, selected active domestic municipalities, derived parent links and disambiguated duplicate display names.",
}


def project_pair(sources, observations, baseline):
    require(all(source["profile"]["id"] == CATALOGUE_PROFILE for source in sources.values()), "reviewed catalogue profile required")
    records, extras = catalogue_candidates(sources)
    payloads, counts = {}, {}
    for kind, items in records.items():
        rows = [item["candidate"] for item in items]
        if kind == "districts":
            rows.sort(key=lambda r: (r["regionCode"], int(r["code"][5:])))
        else:
            rows.sort(key=lambda r: (r["regionCode"], r["districtCode"], r["name"], r["code"]))
            # Retain the checked-in JSON field order, independent of the source sortNumber.
            rows = [{key: row[key] for key in ("code", "name", "regionCode", "districtCode", "country")} for row in rows]
        require(rows == baseline[kind][kind], f"{kind}: reviewed migration requires exact record and ordering parity; inspect reconciliation diagnostics")
        obs = observations[kind]
        payloads[kind] = {"metadata": {
            "source": f"{PUBLISHER} — {obs['acronym']} / {obs['classifierCode']}",
            "datasetName": obs["officialName"], "classifierCode": obs["classifierCode"],
            "license": "CC-BY-4.0", "licenseUrl": LICENCE_URL,
            "sourceUrl": obs["sourcePage"], "sourceFileUrl": obs["downloadUrl"],
            "sourceVersion": obs["sourceVersion"], "sourceRowMetadataDate": obs["metadataDate"],
            "acquiredOn": obs["manuallyAcquiredAt"], "acquisitionTimePrecision": obs["timePrecision"],
            "sourceBytes": obs["bytes"], "sourceSha256": obs["sha256"],
            "lastUpdated": obs["manuallyAcquiredAt"], "complete": True,
            "transformation": TRANSFORMATIONS[kind], "notice": "OpenSK is not operated or endorsed by ŠÚ SR.",
        }, kind: rows}
        require(len(rows) + len(extras[kind]) == len(sources[kind]["rows"]), f"{kind}: incomplete source accounting")
        counts[kind] = {"sourceRows": len(sources[kind]["rows"]), "matched": len(rows),
                        "sourceOnly": [{"code": entry["code"], "classification": entry["classification"]} for entry in extras[kind]]}
    return payloads, counts


def run_import(districts_file, municipalities_file, *, stage=False):
    data = ROOT / "data"
    manifest = json.loads(MANIFEST.read_bytes())
    require(manifest.get("acquisitionStatus") == "MANUAL_FILES_SUPPLIED", "manual acquisition evidence required")
    require({entry["classifierCode"]: entry["sha256"] for entry in manifest["files"]} == REVIEWED_HASHES,
            "capture not covered by the reviewed production rights decision")
    baseline = {path.name: path.read_bytes() for path in data.glob("*.json")}
    sources, observations = load_capture(manifest, {"0024": districts_file, "0025": municipalities_file})
    pair, counts = project_pair(sources, observations, {kind: json.loads(baseline[f"{kind}.json"]) for kind in sources})
    with tempfile.TemporaryDirectory(prefix="opensk-lsuj-validate-") as temp:
        context = Path(temp)
        for name, raw in baseline.items():
            (context / name).write_bytes(raw)
        for kind, payload in pair.items():
            (context / f"{kind}.json").write_bytes(serialize(payload))
        validate_datasets_before_write(context)
        errors = check_staged_geography(context)
        require(not errors, "cross-dataset geography references failed: " + "; ".join(errors))
    require(baseline == {path.name: path.read_bytes() for path in data.glob("*.json")}, "production changed during validation")
    if stage:
        generated = data / "generated"
        require(generated.resolve() == ROOT.resolve() / "data" / "generated", "generated directory symlink not supported")
        generated.mkdir(exist_ok=True)
        destination = generated / "susr-geography"
        require(not destination.exists() and not destination.is_symlink(), "stage already exists; move the reviewed pair aside first")
        with tempfile.TemporaryDirectory(prefix=".susr-pair-", dir=generated) as temp:
            pending = Path(temp) / "pair"
            pending.mkdir()
            for kind, payload in pair.items():
                (pending / f"{kind}.json").write_bytes(serialize(payload))
            pending.rename(destination)
    return {"datasets": counts, "dryRun": not stage, "productionWrites": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--districts-file", type=Path, required=True)
    parser.add_argument("--municipalities-file", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Validate without persistent output (default)")
    mode.add_argument("--stage", action="store_true", help="Stage both files together under data/generated; never write production")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(run_import(args.districts_file, args.municipalities_file, stage=args.stage), indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        print(f"LSUJ import stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
