# Release Readiness

## Current Status

OpenSK API is pre-1.0. The authoritative project version is in [`version.py`](../version.py) and `GET /`; `/v1` and response `metadata.version: "v1"` remain independent namespace identifiers. Runtime requests use local normalized datasets only. OpenAPI exposes 42 GET operations. The candidate stable scope is defined in [1-0-scope.md](1-0-scope.md).

The legacy local annotated `v1.0.0` tag points to an application reporting `1.0.0-rc.6`. Preserve it regardless of current remote visibility; see the [versioning policy](versioning.md).

**`READY_FOR_DEVELOPER_PILOT`** on a maintainer-approved local/reviewed candidate, **`NO_GO_STABLE_RELEASE`** for the current host. The repository candidate passed `PORTALVS_PRODUCTION_DEPENDENCY_EXIT_VERIFIED`; the public host was still serving legacy PSC at audit time. See the [0.23.20 audit](research/stable-release-readiness-02320.md) for reproduction and platform evidence.

## Readiness matrix

| Classification | Evidence / affected scope | Severity | Blocks stable? | Resolution / owner |
| --- | --- | --- | --- | --- |
| Stable release blocker: public deployment still on restricted PSC | Live root `0.23.17`; `/v1/sources/psc` identified PortalVS classifier 42 | High | Yes | Maintainer: prioritize replacing that deployment with the reviewed migration, or arrange temporary withdrawal if delayed. Verify root/OpenAPI, PSC source and fields after authorized deployment. No rollback to legacy PSC. |
| Pre-release operational action: candidate not committed or Linux-verified | GitHub `verify` passed for `main`, not this candidate; no migration PR or remote branch was found | High | Yes, release gate | Maintainer: review/stage the migration and consolidation, obtain required `verify` for the exact candidate and review diffs before merge. |
| Pre-release operational action: hosting settings and release identity | Render Blueprint exists; deployed SHA, dashboard settings and edge/proxy log retention unverified | High | Yes, release gate | Maintainer/hosting provider: compare actual settings, review sensitive URL log handling, verify exact deployed SHA and smoke from final `main`. |
| Pre-release action: PSC consumer transition | [Intentional contract revision](research/register-adries-psc-production-migration.md#api-changes-and-migration-guidance) | Medium | Yes, before a stable promise; not before legacy exit | Maintainer: publish migration guidance to existing consumers and use the pilot to test representative clients. Fix actual blockers, not cosmetic differences. |
| Maintainer decision: scope and stable label | [42-operation candidate scope](1-0-scope.md); legacy annotated tag | Medium | Sign-off required | Maintainer: accept limited scope, including non-authoritative company seed fields, and choose an unambiguous SemVer/tag without moving old refs. |
| Accepted limitation: evidence precision | School version, company field-level citations, MIRRI version, residual ECB database-right precision | Low | No for documented projections | Maintainer/source owner: retain exact existing basis and conservative wording; targeted question only if needed. No RPO import. |
| Accepted limitation: incomplete or historical domains | PSC occurrences, bounded calendar, TED_PARTIAL, aggregate schools, selected elections, reviewed ITMS21+, old plate districts and phone-area unmatched rows | Low | No | Maintain scope, privacy boundaries, snapshot age and manual refresh notes. |
| Post-release improvement: refresh cadence/automation, SDKs and broader coverage | Snapshot-latest ECB, dated school/TED sources, no user-backed SDK need yet | Low | No | Maintainer: refresh or extend only in response to demonstrated need and new reviewed source evidence. |

## Accepted Limitations

- 1.0 may expose partial datasets if coverage is explicit and behavior is stable.
- School facility counts are aggregate-only; `/v1/schools` is intentionally out of scope.
- Vehicle registration codes are historical/reference only and do not decode current full plates.
- Phone-area dataset may retain 3 unmatched local geography links if documented.
- Company lookup may remain seed-backed if this is explicit and not marketed as full RPO coverage.
- VAT registration lookup remains absent until privacy handling is approved.
- ŽRSR/trade registration lookup remains absent until source acquisition and privacy handling are approved.
- Streets/address lookup remains absent until source acquisition, reuse, and street-only privacy handling are approved.
- Healthcare-facility lookup remains absent until source acquisition, reuse, IdZZ-bearing record shape, and facility-only privacy handling are approved.
- Public procurement notices may remain TED_PARTIAL if explicit attribution, 100-record snapshot scope, and non-ÚVO status are documented.
- Institution-level school lookup remains absent until source acquisition, reuse, stable identifier, coverage, refresh, and privacy gates pass.
- Court-decision lookup remains absent until Ministry/court-source reuse/redistribution terms, metadata-only privacy projection, published-decision scope, Constitutional Court coverage, and full-text exclusion are approved.
- Free-tier Render cold starts are acceptable if smoke tests retry or operators account for them.

## Operational Readiness

- Render configuration is checked in as `render.yaml`.
- Build command is `python -m pip install --require-hashes -r requirements.txt`; CI installs the separate development lock, constrained to the same runtime versions.
- Python is declared in `.python-version`; CI reads that file and Render's native Python runtime uses it. Update the interpreter patch and dependency locks deliberately and test in a fresh environment.
- Start command is `uvicorn main:app --host 0.0.0.0 --port $PORT --no-access-log`. Account-bearing paths are not logged by Uvicorn; proxy/CDN logging still needs a hosting-side review.
- The Blueprint declares `autoDeployTrigger: checksPass`. Authenticated GitHub evidence confirms strict, required `verify` on `main` (administrator enforcement disabled); the Render dashboard setting was not verifiable. Check the Blueprint bindings and deploy settings before using the protected branch for release.
- No application-specific environment variables are required beyond Render-provided `PORT` and `RENDER`; the rate limiter is auto-enabled under `RENDER=true` and can be overridden with `OPENSK_RATE_LIMIT_ENABLED` (`auto|true|false`).
- The application rate limiter (100 requests/60 s/client-IP, fixed window, in-memory process-local) protects the single-instance deployment; policy and evidence in `docs/rate-limiting-contract.md`. It is not a globally exact quota across multiple instances; revisit shared-state limiting on that documented trigger.
- The `Public Smoke` GitHub Actions workflow runs `scripts/smoke_test.py --expect-rate-limit` daily (06:17 UTC, `workflow_dispatch` available) against the public deployment with a bounded `/v1/health` warm-up for free-tier cold starts. It is a best-effort daily external check — not an uptime SLA, incident management, or latency monitoring. Its own Actions failure status is the alerting channel; no external monitoring service is used. Caveat: GitHub auto-disables scheduled workflows after 60 days of repository inactivity — re-enable via any commit or the Actions UI.
- Runtime datasets are checked in under `data/`; missing required files should fail fast through tests, dataset validation, or endpoint errors rather than silently fetching upstream data.
- `/v1/health`, `/docs`, `/openapi.json`, and `scripts/smoke_test.py` are the minimum deployment verification surfaces.
- Public smoke tests may show stale deployment versions until Render has redeployed the latest `main`.

## Post-1.0 Backlog

- Broader company/RPO import after acquisition, licence, provenance, rate-limit, and privacy clearance.
- Any broader postal directory or validation capability requires a distinct authority and product review; not a current PSC promise.
- Automated scheduled dataset refreshes.
- Future `/v2` cleanup if a uniform response shape is desired.
- Additional endpoint domains only after source/licence and privacy review.
- VAT registration lookup after privacy gate approval and normalized dataset-size review.
- ŽRSR/trade registration lookup after official machine-readable source, reuse, acquisition, and privacy gates pass.
- Streets/address lookup after official source/reuse gates pass and dataset size is reviewed.
- Healthcare-facility lookup after official source/reuse/privacy gates pass and dataset size is reviewed.
- Verified ÚVO NATIONAL procurement replacement or larger TED refresh after exact attribution and acquisition review.
- Institution-level schools endpoint after an approved MŠVVaM/RIS/CVTI source, stable identifier, privacy-safe field subset, and refresh workflow are verified.
- Court-decision endpoint after approved Ministry/court source reuse terms, metadata-only privacy projection, stable source URLs, and full-text exclusion are verified.

## Required Verification For 1.0

- `python scripts/validate_datasets.py`
- `python scripts/check_referential_integrity.py`
- `python -m pytest -q`
- `python -m ruff check .`
- `python scripts/check_docs.py`
- `python -m pip_audit -r requirements.txt --disable-pip --require-hashes`
- `python -m compileall -q main.py version.py scripts routers services tests schemas`
- `git diff --check`
- Local smoke test against a running app
- Public smoke test against Render after deployment from release commit
- Documentation review for source/licence, privacy, dataset coverage, API contract, and versioning

## Proposed 1.0 Release Procedure

1. Review the migration and 0.23.20 consolidation, obtain candidate Linux CI, then coordinate authorized replacement of legacy PSC on the host. Run the developer pilot and address any material findings. Confirm [scope](1-0-scope.md) without extending it.
2. Resolve legacy tag ambiguity and select an unused release version/tag. Update `version.py`, changelog, lockfiles if needed and release documentation in the final release PR.
3. Review and merge that PR through required CI. Record the exact resulting commit SHA; start from clean `main`.
4. Install hash-locked development dependencies in a fresh environment and run all required verification above, including a local smoke test against that exact versioned commit.
5. Deploy that exact commit to Render after checks pass. Confirm Render's deployed commit and root/OpenAPI versions, then run the public smoke suite with `--expect-rate-limit`.
6. Only after those checks succeed, create the chosen immutable tag at the verified commit and publish release notes with coverage, licensing, compatibility and migration caveats.
7. If code or version changes after verification, repeat deployment and smoke verification before tagging. Do not tag a different commit from the one tested.

This checklist documents a future explicit release operation; it is not an instruction to publish a stable release while blockers remain.

Direct-array responses and `/v1/ico/{ico}` are intentionally retained. This checklist does not authorize deployment, promotion or publication by itself.

## 0.23.20 PSC deployment gate

1. Before approving the merge, confirm the required Linux `verify` result for the PR head, notify affected PSC consumers, and confirm whether merging to `main` triggers a Render deployment. Merge only with maintainer approval; do not bypass the required check.
2. Verify Render's branch, build/start commands, health check, checks-passed trigger and proxy access-log handling against the configuration above. Confirm the deployment event's commit SHA matches the reviewed merged `main` commit; a version response proves the version, not the commit SHA. Wait for healthy service and then run the checks below from the merged `0.23.20` checkout (Bash, Python and curl):

   ```bash
   export BASE_URL=https://opensk-api.onrender.com
   curl -fsS --retry 5 --max-time 25 "$BASE_URL/v1/health"
   python scripts/smoke_test.py --base-url "$BASE_URL" --expect-rate-limit
   python - <<'PY'
   import json
   import os
   from urllib.error import HTTPError
   from urllib.request import urlopen

   def get(path):
       try:
           with urlopen(os.environ["BASE_URL"] + path, timeout=20) as response:
               return response.status, json.load(response)
       except HTTPError as error:
           return error.code, json.load(error)

   status, spec = get("/openapi.json")
   assert status == 200 and spec["info"]["version"] == "0.23.20"
   assert sum("get" in item for item in spec["paths"].values()) == 42
   status, body = get("/v1/sources/psc")
   source = body["data"]
   assert status == 200 and "Register adries" in source["source"]["name"]
   assert "CC0-1.0" in source["licence"]["name"] and "CC BY 4.0" in source["attribution"]
   status, body = get("/v1/psc/01001?include=geography")
   item = body["data"]
   assert status == 200 and body["metadata"]["version"] == "v1"
   assert item["matchCount"] == len(item["matches"]) == 2
   for match in [item, *item["matches"]]:
       assert match["municipalityCode"] and match["geography"]
       assert not {"city", "deliveryPost", "validFrom", "validTo"} & match.keys()
   status, body = get("/v1/psc?deliveryPost=Zilina")
   assert status == 400 and body["error"]["code"] == "INVALID_FORMAT"
   status, body = get("/v1/psc/99999")
   assert status == 404 and body["error"]["code"] == "NOT_FOUND"
   status, body = get("/v1/psc/stats")
   assert status == 200 and body["data"]["coverage"] == "partial"
   assert (body["data"]["uniquePscCount"], body["data"]["recordCount"]) == (1414, 3258)
   print("Verified Register adries PSC source and 0.23.20 contract")
   PY
   ```

3. If verification fails, stop promotion and investigate or temporarily withdraw the affected PSC service with maintainer authorization. Do not roll back to the restricted PortalVS snapshot. This deployment check is separate from stable-release or tag approval.
