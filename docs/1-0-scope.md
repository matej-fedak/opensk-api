# Candidate 1.0 Scope

Scope alignment: project **0.23.20**, including all **42 GET operations** in the current candidate contract. This is a scope recommendation, not release authorization. Routes in the first table are `INCLUDE_STABLE` where unqualified and otherwise `INCLUDE_WITH_EXPLICIT_SCOPE`; that latter decision applies to all routes in the second table. No current route is recommended for removal.

This document freezes the intended first stable scope candidate; version/tag choice is separate. Swagger and OpenAPI delivery paths are tooling, not additional schema-listed operations.

## Included In 1.0

These domains are intended to receive a stable compatibility commitment if the listed source evidence is retained before release:

| Domain | Routes | Scope decision | Required pre-1.0 work |
| --- | --- | --- | --- |
| Project metadata and health | `/`, `/v1/health` | Include | Final deployment verification. |
| Source catalogue | `/v1/sources`, `/v1/sources/{source_id}` | Include | Curated public projection only; catalogue presence is not a data endpoint or reuse grant. Keep snapshot and catalogue dates distinct. |
| IBAN validation | `/v1/iban/validate/{iban}` | Include | Local format/checksum and Slovak structure validation, not account existence; `no-store`, no validators. Never use real accounts as documentation examples. |
| Business days | `/v1/business-days/check`, `/v1/business-days/add`, `/v1/business-days/between` | Include with bounded calendar | Monday–Friday minus statutory days of rest, verified 2024–2030 only; working state holidays remain business days; not a bank settlement calendar. |
| Exchange rates | `/v1/exchange-rates/latest`, `/v1/exchange-rates/{date}` | Include with ECB conditions | Local full-history EUR reference snapshot, exact decimal strings, informational use only. `latest` is snapshot-latest; exact dates have no fallback; retain attribution/modification notices. |
| Regions | `/v1/regions`, `/v1/regions/{code}` | Include with Eurostat conditions | Eight Slovak NUTS3 regions; acknowledge Eurostat, disclose adaptation and non-responsibility. |
| Banks | `/v1/banks`, `/v1/banks/{code}` | Include with NBS conditions | Reuse resolved; v226 / effective 2026-10-08 refreshed/audited in 0.23.8. Direct bank/IBAN attribution/version/effective/download metadata; retain NBS conditions and OpenSK-derived-field disclosure. |
| Phone areas | `/v1/phone-areas`, `/v1/phone-areas/{code}`, `/v1/phone-areas/search` | Include with limitations | Telecom regulator reply received 2026-11-02 resolves the requested storage, JSON transformation, API/commercial redistribution and derived-join scope; retain factual attribution/transformation disclosure and the 3 unmatched-row warning. |

## Included With Documented Limitations

These domains may be stable if limitations remain explicit and source rights are acceptable:

| Domain | Routes | Scope decision | Limitation |
| --- | --- | --- | --- |
| Districts | `/v1/districts`, `/v1/districts/{code}` | Include with CC BY 4.0 conditions | Local LSUJ1 snapshot; keep attribution, modifications and compatibility IDs. |
| Municipalities | `/v1/municipalities`, `/v1/municipalities/{code}` | Include with CC BY 4.0 conditions | Local LSUJ2 snapshot; keep attribution and modifications; not an address directory. |
| PSC | `/v1/psc`, `/v1/psc/{psc}`, `/v1/psc/search`, `/v1/psc/stats` | Include as partial registered-address occurrences | Not a postal directory or validity service; [breaking pre-1.0 migration](research/register-adries-psc-production-migration.md). |
| Public holidays | `/v1/holidays/{year}` | Include as bounded statutory calendar | 112 dates generated offline from Act 241/1993, verified 2024–2030 only; preserve `isStateHoliday`/`isDayOfRest` and date-exact exceptions. NBS corroborates, not the permission basis; future law can change the calendar. |
| Company/IČO | `/v1/companies/{ico}`, `/v1/ico/{ico}` | `INCLUDE_AS_SEED_BACKED` | Four factual samples, contact addresses and non-authoritative legacy legal fields. Keep the alias; no national RPO completeness. |
| Vehicle registration codes | `/v1/vehicle-registration-codes`, `/v1/vehicle-registration-codes/{code}`, `/v1/vehicle-registration-codes/search` | Include as reference-only | Historical district abbreviations from the reviewed regulation; no current plate, vehicle, or owner lookup. |
| School facility counts | `/v1/school-facility-counts`, `/v1/school-facility-counts/stats` | Include as aggregate-only | Snapshot valid 2025-09-15; publisher states Creative Commons BY, version unspecified; no institution-level directory. |
| Public procurement notices | `/v1/procurement-notices`, `/v1/procurement-notices/{id}`, `/v1/procurement-notices/search`, `/v1/procurement-notices/stats` | Include as TED_PARTIAL | 100 reviewed Slovak-buyer notice references under the TED notice-specific terms, not national ÚVO coverage. |
| EU-funds project references | `/v1/eu-funds/projects`, `/v1/eu-funds/projects/{projectCode}` | Include as partial ITMS21+ references | Title-free, positively reviewed legal-entity projects only; 4,561 of 4,574 acquired, whole-project privacy exclusion. Generic catalogue CC BY, no invented version/currency; manual snapshot, no payments/ITMS2014+/rich domains. [Contract](eu-funds.md). |
| Election aggregates | `/v1/elections`, `/v1/elections/{electionId}/results`, `/v1/elections/{electionId}/parties` | Include as selected NRSR2023 historical aggregates | 2,927 native units including foreign Cudzina and 25 national parties; no precinct, municipality-party or person records. Publisher-confirmed CC BY 4.0 with attribution/modification/non-endorsement; manual official downloads only, contextual-inference caveat, no automatic second election. [Contract](elections.md). |

## Excluded From 1.0

These roadmap domains are explicitly outside the first stable release. They do not block `1.0.0` while excluded.

| Domain | Reason |
| --- | --- |
| Broader RPO/company import | Acquisition, provenance, redistribution, and privacy gates remain unresolved. |
| ŽRSR/trade registrations | No approved machine-readable non-scraping source with reuse rights and privacy strategy. |
| VAT/DPH endpoint | Official source verified, but no reliable natural/legal subject discriminator. |
| Streets/Register adries | No approved anonymous reusable street distribution; address-point privacy risk. |
| Healthcare facilities/providers | No approved record-level source with reuse rights and deterministic facility-only privacy filtering. |
| Institution-level schools/universities | RIS/CVTI candidates lack reuse, acquisition, identifier, coverage, and privacy gates. |
| Court decisions | Ministry OpenAPI was researched in 0.22.0, but reuse/redistribution, privacy, published-decision scope, and full-text gates remain unresolved; no endpoint or dataset is added. |
| National statistics endpoints | Not implemented; future source-discovery candidate only. |
| Current vehicle plate decoding | Deliberately excluded; only historical district abbreviations exist. |

## Must Fix Before 1.0

See the [readiness matrix](release-readiness.md). Preserve existing direct arrays, pages, nullable values, status codes, the IČO alias and operation IDs as documented in the [v1 contract](api-contract-v1.md); a uniform envelope is not a pending stability requirement. Confirm existing clients can migrate off the retired PSC semantics. Maintainer approval is needed for the limited product scopes and the stable version, not for expanding any source.

## Not 1.0 Blockers While Excluded

- ŽRSR source acquisition.
- VAT privacy strategy.
- Streets source acquisition.
- Healthcare-facility source acquisition.
- Institution-level school source acquisition.
- Court-decision source/reuse/privacy approval.
- ÚVO NATIONAL procurement replacement.
- Scheduled ingestion automation.
- PostgreSQL, Redis, background workers, or provider fallback infrastructure.

## Next Milestone

Review the migration and obtain exact-candidate CI, then run the [5–10 developer pilot](developer-adoption.md) against the reviewed candidate, not the current legacy host. No dataset expansion is queued.
