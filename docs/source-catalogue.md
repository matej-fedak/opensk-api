# Public Source Catalogue (`/v1/sources`)

Since **0.23.17**, `/v1/sources/districts` and `/v1/sources/municipalities`
identify the independently generated ŠÚ SR LSUJ1/LSUJ2 snapshots, with verified
CC BY 4.0 reuse for the [reviewed projections](research/susr-geography-production-rights.md).
`lastUpdated: 2026-11-27` is the documented manual acquisition day, not the
publication date. From **0.23.19**, `/v1/sources/psc` identifies the CC0 Register
adries occurrence source, separately credits CC BY 4.0 linked geography, and
reports acquisition day 2026-12-01 and partial coverage. See the [migration decision](research/register-adries-psc-production-migration.md).

Since 0.23.8, `banks` is aligned with NBS v226 / effective 2026-10-08 / downloaded
2026-10-15T16:23:00Z. Rights remain NBS Terms of Use + the 2026-10-14 clarification,
not MIT data licensing. Bank/IBAN success metadata now also carries dataset-derived
attribution, version/effective/download/file/hash/transformation provenance, so
discovery does not depend solely on `/v1/sources/banks`. This does not add a route
or expose internal registry fields in the source catalogue's curated model.

Since 0.23.15, `phoneAreas` is licence **verified** by the regulator's direct
2026-11-02 clarification of the retained outbound request. The public name says
“Direct institutional reuse clarification … no formal licence named”; limitations
state the permitted requested scope, three unmatched local geography rows and
MIT/code versus regulator/data separation. Dataset `lastUpdated` deliberately
stays `2026-09-15`; reply/`lastChecked` is `2026-11-02`. Factual attribution and
transformation disclosure are exposed without inventing mandatory wording.
The byte-frozen dataset's historical embedded metadata is not rewritten.

Since 0.23.13, `holidays` describes **112 statutory-rule-generated dates across
2024–2030**, with distinct `isStateHoliday`/`isDayOfRest` semantics. Act 241/1993
is the rule source; NBS pages are corroboration only, not a blanket dataset
licence. Coverage is bounded and future law must be reviewed before extension.

`GET /v1/sources` and `GET /v1/sources/{id}` expose a **curated public projection** of the internal source registry (`data/sources.json`). The registry contains maintainer workflow material; the public surface deliberately exposes only consumer-relevant provenance. The registry file is never served verbatim.

## Public Schema

Each entry has the typed shape (`schemas/sources.py`):

```json
{
  "id": "procurementNotices",
  "name": "Public procurement notices",
  "status": "production",
  "coverage": "partial",
  "source": { "name": "TED Search API Slovak-buyer procurement notice snapshot", "url": "https://..." },
  "licence": { "status": "verified", "name": "TED notice reuse (Commission Decision 2011/833/EU)", "termsUrl": "https://ted.europa.eu/en/legal-notice" },
  "attribution": "Source: TED (Tenders Electronic Daily), Supplement to the Official Journal of the European Union, Publications Office of the European Union. OpenSK normalized an incomplete Slovak-buyer snapshot; not the authentic notices or the national ÚVO register.",
  "lastUpdated": "2026-09-29",
  "lastChecked": "2026-12-02",
  "updateCadence": "manual",
  "limitations": ["Includes only Slovak-buyer notices in the current 100-record TED snapshot.", "Not the national UVO procurement register."]
}
```

All keys are always present; unavailable values are explicit `null`, never omitted. Entry `lastUpdated` describes the snapshot (e.g. acquisition, rule verification or latest publication date as documented), `lastChecked` describes evidence review, and envelope `metadata.lastUpdated` plus `Last-Modified` identify the catalogue revision. A rights-only edit does not refresh the data. Update `SOURCES_LAST_UPDATED` with public registry/projection edits. The example shows two of the entry's limitations for brevity.

## Public vs Internal Field Boundary

| Internal registry field | Public exposure |
| --- | --- |
| `status`, `coverage` (internal vocabulary) | mapped to public enums |
| `sourceName`, `sourceUrl` | `source.name`, `source.url` |
| `licence` (long text) | replaced by curated `licence.name` or `null` |
| `licenceStatus` (long text) | mapped to `licence.status` |
| `termsUrl` | exposed only when it is a real URL ("pending" becomes `null`) |
| `attribution` | passed through |
| `lastChecked`, `lastUpdated`, `updateCadence` | exposed (`updateCadence` curated per id) |
| **Internal-only, never exposed** | `redistributionStatus`, `riskLevel`, `nextAction`, `notes`, `sourceFileUrl`, `sourceDocumentationUrl`, `candidateSourceUrls`, `updateFrequency` |

## Public Status Vocabulary

`status` (how available the domain is via OpenSK):

- `production` — served from a checked-in runtime dataset
- `seed` — served from a small seed-backed dataset (companies)
- `historical` — served, but explicitly historical/reference only (vehicle registration codes)
- `research` — investigated, with retained tooling/evidence, but not served (VAT registrations)
- `blocked` — gates confirmed failing; not served (ŽRSR, streets, healthcare facilities, school directory, court decisions)

`coverage` (how much of the domain the served data covers): `complete`, `partial`, `seed`, or `null` (not served). Status and coverage are independent: `production + partial` is a first-class combination (TED snapshot).

`licence.status`: `verified`, `identified`, `pending`, `blocked` — derived deterministically from the internal `licenceStatus` wording. Nothing is upgraded manually; unresolved stays unresolved.

## Mapping Rules (deterministic, snapshot-tested)

1. Runtime dataset present and id is companies -> `seed`; vehicle registration codes -> `historical`; otherwise -> `production`.
2. No runtime dataset and internal `redistributionStatus` starts with "blocked" -> `blocked`; otherwise -> `research`.
3. Coverage: `complete -> complete`, `partial -> partial`, `seed-backed -> seed`, `unknown -> null`.
4. Licence: `licenceStatus` starting with "blocked" -> `blocked`; containing "pending" -> `pending`; containing "identified/listed/retained" -> `identified`; containing "verified" -> `verified`; otherwise `pending`.

Per-id curated values (public names, limitations, update cadences, licence names) live in `services/sources_service.py`.

0.23.2 added an eighteenth domain, `elections`, initially `research`, coverage `null`, licence `pending`. **0.23.14 promotes it to `production`, coverage `complete` for selected tables, licence `verified`** after the 2026-10-30 ŠÚ SR reply and manual file acquisition/full reconciliation on 2026-10-31. Only selected NRSR2023 native-unit summaries/national party results are served; CC BY 4.0 attribution/modification/non-endorsement notices and manual-only acquisition remain. No municipality-party/precinct/person records or anonymity claim. [Scope and refresh](elections.md).

0.23.3 added a nineteenth domain, `exchangeRates`, as `research` with licence `verified`. 0.23.4 promotes it to `production` with coverage `complete` (complete relative to the imported ECB full-history eurofxref feed — not all world currencies, not live FX, not every calendar date): `data/exchange_rates.json` is a checked-in runtime dataset served by `/v1/exchange-rates`, its `lastUpdated` tracks `EXCHANGE_RATES_LAST_UPDATED`, and its limitations state the informational-only/ECB-publication-date semantics plus the manual offline refresh lag.

0.23.6 added a twentieth domain, `euFunds`, initially research-only. **0.23.7 promotes it to `production`, coverage `partial`, licence `verified`**: MIRRI project-specific national-catalogue CC BY declaration, version not separately identified. The local title-free ITMS21+ 2021–2027 project references include only positively reviewed legal-entity beneficiaries (4,561 of 4,574 acquired projects, 13 wholly privacy-excluded). Snapshot date 2026-10-15; manual refresh, not live/all Slovak funds, no ITMS2014+/payments/procurement/irregularity surface. Explicit MIRRI attribution and OpenSK transformation/privacy-minimization notice. Contract/acquisition/refresh: `docs/eu-funds.md`.

## Filters

`GET /v1/sources` supports `status`, `coverage`, and `q` (substring over id, public name, and source name). No pagination: the registry is small and list-style small routes in OpenSK return arrays directly.
