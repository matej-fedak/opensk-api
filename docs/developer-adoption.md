# Manual developer pilot

**Next after migration review and CI:** ask **5–10 external developers** to try the candidate and report concrete integration friction. No pilot or outreach has taken place.

The **maintainer** selects and contacts participants, with honest pre-1.0, snapshot and source-reuse caveats. Keep the pilot appropriately scoped and explain the [revised PSC contract](research/register-adries-psc-production-migration.md) to existing consumers. Possible contacts: slovensko.digital community, Slovak university CS/data students, civic-tech developers, and builders of Slovak geography/business/finance utilities. No messages are sent automatically.

## A short task, not a survey campaign

Give participants the reviewed commit and approved base URL (or a local checkout/setup). Use `/docs` and `/openapi.json` on that base, not an unverified legacy deployment. Start with only the [quickstart](quickstart.md), without a repository walkthrough. Ask each participant to try:

1. `GET /`, then `/v1/health`. Record time from opening the quickstart to the first successful request and distinguish the project version from `v1`.
2. `GET /v1/psc/01001?include=geography`. Iterate all `matches`, then try `99999`: explain why absence is not invalidity. Existing users should note any dependency on the retired fields/filter.
3. Use one returned `municipalityCode` with `GET /v1/municipalities/{code}`; identify its district and region.
4. `GET /v1/psc?psc=01001&limit=1`, then add `offset=1`; distinguish page `count` from matching `total`.
5. `GET /v1/business-days/check?date=2026-09-15`: explain how `isHoliday` and `isBusinessDay` can both be true.
6. `GET /v1/sources` and `/v1/sources/psc`: decide whether coverage, snapshot age and separate attribution bases suit the task. If useful, load OpenAPI in normal client tooling locally; do not publish an SDK.

Record completed tasks out of six, first-success time (mark cold starts separately), unclear fields, unexpected status/error codes, where help was needed and missing docs. Summarize counts and median first-success time for participants with a measured result; report repeatable defects with steps. No scoring threshold or stable-release promise.

## Collect manually

Use an issue or maintainer notes, with participant consent; do not collect account numbers, personal addresses, secrets or raw IPs.

| Prompt | Notes to collect |
| --- | --- |
| Endpoint attempted | Method/path and nonsensitive example parameters |
| Intended task | What they wanted to build or decide |
| Friction | What was confusing; where they stopped |
| Contract | Missing fields, nullable/array/page surprises, client-tool errors |
| Failure | HTTP status/error code, expected versus observed result |
| Documentation | Missing explanation or copy-paste example |
| Value | Would they use OpenSK again, and for what? |

Triage repeated integration failures first, then documentation gaps, then requested fields/features with actual use cases. Keep coverage or source-permission requests separate from contract bugs. Avoid an SDK until outside developers demonstrate the OpenAPI is useful and identify a concrete need. The rejected historical PortalVS successor is not a PSC fallback.

No analytics, tracking infrastructure, automatic outreach or marketing plan is required. After the pilot, summarize actual tasks, recurring blockers and proposed fixes before choosing the next implementation milestone.
