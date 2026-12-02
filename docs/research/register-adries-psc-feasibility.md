# 0.23.18 — Register adries PSC replacement feasibility

> Historical decision. [0.23.19](register-adries-psc-production-migration.md) implements a maintainer-approved revised contract, not an exact legacy replacement. Reproduce the original comparison with the analyzer's now-required `--legacy-baseline` exact private capture argument.

**2026-12-01 · Research only · `NO_GO_REGISTER_ADRIES_PSC` for production replacement.**
MV SR's openly declared CSVs can support a **postal-code occurrence at a registered address in an administrative unit**. They cannot transparently replace `/v1/psc`: the exports have no delivery post, no postal assignment dates, and a different set of code–municipality pairs. The eight regional files also disagree with the nationwide export and are not a single certified vintage. A separately scoped occurrence product is worth considering, not approved for publication.

The focused branch starts at observed upstream `origin/main` `7e6c854` (0.23.17); the initial checkout was a clean geography feature branch, and local `main` was behind. The existing PSC snapshot remains PortalVS-derived, Red, frozen and `NO_GO_SUCCESSOR_PSC`. No production dataset, registry, route, or freshness change; no 1.0 readiness claim.

## Correspondence and previous evidence

The [2026-12-01 outreach update](source-licence-outreach.md) supersedes the postal `SENT_AWAITING_REPLY` checkpoint. The maintainer reports a response recommending MV SR Register adries under CC0, including redistribution and commercial use. For Slovenská pošta's downloadable database the response accepts internal snapshots, but cautions about public dissemination, standalone sale, and a competing public database. This is **not** public redistribution permission for those files or PortalVS. Only supplied excerpts and the reported date were available: sender identity, institutional signing authority, time/zone, headers and Message-ID could not be independently verified. No private message or headers are published; no follow-up sent.

The [0.17.0 street investigation](streets-source.md) and [0.23.11 recheck](psc-administrative-mapping.md#conditional-official-address-register-fallback) encountered HTML/application shells and an eID/mailbox workflow, without finding a bulk export. The new result uses documented catalogue metadata, not frontend interfaces, the mailbox route, or the third-party `registeradries.sk` API. It does not approve any street feature.

## Official discovery and acquisition

Direct GET of both catalogue `/datasety/…` leads returned 200 HTML application shells (524 bytes each); the MV portal root redirected to its HTML home. The catalogue's [SPARQL documentation](https://slovak-egov.atlassian.net/wiki/spaces/opendata/pages/20054419/Poskytuje+port+l+data.slovensko.sk+API+na+strojov+z+skavanie+otvoren+ch+dajov) identifies `https://data.slovensko.sk/api/sparql?query=…`. Bounded DCAT queries returned the exact dataset/distribution/terms URIs and `dcat:downloadURL` values. [Manifest](register-adries-psc-acquisition.json): queries, hashes, publisher file names/IDs/URLs, UTC acquisition instants, observed HTTP evidence and nulls for unavailable dates/headers. No scraping or authentication was used.

| Catalogue record | Publisher and scope | Result |
| --- | --- | --- |
| [Adresy podľa krajov (csv)](https://data.slovensko.sk/datasety/b27f57f1-7e76-45e0-8968-631f9176b2e9) | MV SR, IČO `00151866`; SK0; quarterly declared; catalogue issued 2019-08-27, modified 2026-08-21 | Eight named regional CSVs (162,991,181 bytes total) and a separate all-regions CSV (162,404,526 bytes). All nine direct HTTPS GETs returned 200 and parsed fully; MIME `text/csv` regionally, `application/octet-stream` nationwide. No archive. |
| [REGISTER ADRIES](https://data.slovensko.sk/datasety/eab8d2e5-33d9-446a-84c2-6317a6320bfa) | Same publisher; SK0 at dataset level; catalogue issued 2015-12-30, modified 2020-07-27; no cadence observed | Single XML-labelled distribution `a39452f2-7658-49a5-ae7c-d07241595763`; the stated service delivers one municipality/part through eID and electronic mailbox, and the HTTPS probe redirected to the MV SR HTML home. No XML acquired; not an anonymous bulk route. |
| [MV SR municipality series](https://data.slovensko.sk/datasety/1277119c-0c20-40c5-9416-30afcc31e7b3) and [district series](https://data.slovensko.sk/datasety/e3b16084-a8e5-4c68-90d3-c96d71511bcc) | MV SR; related consolidated children declare CL000025 and CL000024, respectively | Four exact companion files acquired: two CSVs (436,192 and 9,633 bytes) and two schema HTML files. No raw address rows in these companions. The catalogue's metadata modification dates and declared cadence do not certify currency. |

[Act 125/2015 Coll.](https://static.slov-lex.sk/static/SK/ZZ/2015/125/20240401.html) §4(1) identifies MV SR as register administrator. §§5–7 distinguish the register's administrative/address fields from the **territorial** PSC entered and maintained by the universal postal service provider. §10's agreement-based register access is distinct from downloading these publicly published catalogue files; this review does not authorize formal register services or eID automation.

The eight regional files match their declared regions and collectively contain all eight Slovak regions, all 79 districts and all 2,927 units in reviewed OpenSK geography. The nationwide delivery separately does so too. Seven regional filenames say `08_2026`; Trenčiansky and the nationwide file say `04_2026`. No version, publication day or effective/as-of date for the data was established; these are filename signals only, not assignment dates. The nationwide and separate Trenčiansky aggregates agree for the reported counts. No manual download handoff is needed for this capture.

## Exact-distribution rights

- **Catalogue metadata rights:** no metadata reuse licence established in the queries. The record's title, dates and rights declarations are used as evidence, not treated as an open licence for the catalogue itself.
- **Dataset and distribution rights:** no standalone dataset-level `dct:license`/`dct:rights` was observed for the two candidates in the bounded query. Each of the nine exact CSV distributions points to a separate `legislation:termsOfUse` node declaring the work (`authorsWorkType`), original database (`originalDatabaseType`) and special database rights (`databaseProtectedBySpecialRightsType`) as `http://publications.europa.eu/resource/authority/licence/CC0`. The [EU vocabulary](https://op.europa.eu/en/web/eu-vocabularies/concept/-/resource?uri=http://publications.europa.eu/resource/authority/licence/CC0) calls that value **“Creative Commons CC0 1.0 Universal.”** The XML service and four companions declare the same values for their own distributions; no licence inference for unacquired XML bytes or any sibling datasets. The exact declarations are retained in the manifest, not inferred from HVD status or the reply.
- **CC0 scope:** the [CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/) says, “You can copy, modify, distribute and perform the work, even for commercial purposes, all without asking permission.” The [legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) §1(v)–(vi) includes extraction and database rights; §§2–3 waive the affirmer's rights or give a fallback licence where waiver is ineffective. §4 does not clear others' rights or privacy. No conflicting restrictions were observed in the queried terms or acquired files (plain CSVs, no bundled notices). This supports the exact public exports as declared: do not infer a licence on the postal operator's separate database, on any other third-party material, or on all register data. PSC is entered in MV SR's register under statute; no separate third-party grant or evidence of embedding the postal operator's downloadable database was found. The derived district and region associations use OpenSK's separately sourced geography; do not describe the whole derived product as exclusively CC0 or strip applicable ŠÚ SR attribution/disclosure.

## Observed schema and administrative joins

Every address CSV has the same 11-column ordered header, UTF-8 without BOM, semicolon delimiter. The analyzer accepts an optional UTF-8 BOM, keeps diacritics, and handles identifiers as strings. Companion CSVs are comma-separated UTF-8 with distinct pinned headers and separate documentation.

| Field of interest | Evidence in address CSV |
| --- | --- |
| PSC | `PSC`: five ASCII digits or blank in these files. Syntax is not a postal validity determination. |
| Municipality, district, region | `OBEC`, `OKRES`, `KRAJ` are labels, not administrative identifiers. `OBEC` includes boroughs in Bratislava/Košice and military territorial units. |
| Subdivision / borough, street | `CAST_OBCE` and `ULICA` are labels, no IDs. Boroughs are distinguishable in `OBEC`; an arbitrary `CAST_OBCE` is not a municipality. |
| Address ID / location / numbers | `IDENTIFIKATOR`, `ADRBOD_X`, `ADRBOD_Y`, `SUPISNE_CISLO`, `ORIENTACNE_CISLO_CELE` are address/entrance attributes, not joins to administrative or postal domains. No raw values in output. |
| Record valid/status | Catalogue says “Platné adresy podľa krajov”; no row status, historical flag or validity fields in these CSVs. No historical-address classification was invented. The companion intervals are administrative record intervals only. |
| Postal delivery locality, delivery post, assignment validity | Not present. Neither administrative `OBEC`/`CAST_OBCE` nor file/acquisition dates substitute for these. |

The companion schema documents `countyIdentifier` as a reference to `County/objectId`, `cityIdentifier` as the parent city object for boroughs, and distinguishes those object keys from classifier codes. The analyzer matches the exact `(region, district, municipality)` tuple to a same-publisher companion row that has an explicit district-object parent. It compares the **entire** community and district classifier keys to keys from the reviewed [ŠÚ SR geography model](susr-geography-reconciliation.md), including the documented official/compatibility district suffix transformation and full LSUJ2 construction. OpenSK display titles are not used to invent aliases, and no part of an RA postcode, address ID, or classifier identifier is parsed to infer its parent. Province labels are checked against the eight known geography regions. This exact crosswalk is independently checked against all 79 districts and all 2,927 geography records; no download or refresh of ŠÚ SR was made. Of 3,029 companion municipality rows, 101 are outside the comparison window, 2,927 have verified code/parent candidates, and one remaining companion row does not join and supports no address in these captures. Companion metadata and intervals are not certification of the export dates; this is a snapshot-qualified crosswalk, not a timeless resolver.

The 83 district companion rows supply no populated `changedAt`; the latest populated municipality `changedAt` is `2022-12-22T09:42:03.662000` (zone not supplied), despite daily catalogue cadence. These observations do not date the consolidated exports, but are another reason not to infer synchronization with the 2026 address files from catalogue dates.

## Reconciliation

Regional counts below include each region once; the all-regions file is a separate comparison, never merged or used as fallback. “Well formed” means syntactically valid, not official postal assignment validity. Across both inputs, malformed nonempty PSC and multi-code cell counts were zero; missing values are counted separately.

| Region | Regional rows | Well formed | Blank | Unique PSC in region | Coded pairs | Nationwide rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bratislavský | 160,873 | 160,787 | 86 | 108 | 180 | 159,825 |
| Trnavský | 221,476 | 221,428 | 48 | 165 | 273 | 220,278 |
| Trenčiansky | 188,197 | 188,175 | 22 | 161 | 315 | 188,197 |
| Nitriansky | 278,938 | 278,906 | 32 | 228 | 384 | 277,741 |
| Žilinský | 225,870 | 225,832 | 38 | 166 | 354 | 225,166 |
| Banskobystrický | 240,499 | 240,456 | 43 | 198 | 567 | 239,764 |
| Prešovský | 222,001 | 221,837 | 164 | 216 | 695 | 221,199 |
| Košický | 207,933 | 207,924 | 9 | 181 | 491 | 207,366 |
| Deduplicated/total | **1,745,787** | **1,745,345** | **442** | **1,415** | **3,259** | **1,739,536** |

The nationwide file separately has 1,739,135 well-formed rows, 401 blanks, 1,415 codes and 3,288 coded pairs. Both captures: 2,927 distinct administrative tuples observed, all with a single coded candidate; zero unmatched tuples, code ambiguities, or district/region conflicts. Every observed PSC has at least one coded occurrence. These are capture and geography denominators only; the two PSC sets have equal sizes but different membership.

| Comparison | Candidate | Baseline | Exact intersection | Candidate only | Baseline only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regional PSC vs production PSC | 1,415 | 1,420 | 1,414 | 1 | 6 |
| Regional coded pairs vs production pairs | 3,259 | 3,101 | 3,082 | 177 | 19 |
| Nationwide PSC vs production PSC | 1,415 | 1,420 | 1,414 | 1 | 6 |
| Nationwide coded pairs vs production pairs | 3,288 | 3,101 | 3,081 | 207 | 20 |
| Regional vs nationwide PSC | 1,415 | 1,415 | 1,414 | 1 | 1 |
| Regional vs nationwide coded pairs | 3,259 | 3,288 | 3,249 | 10 | 39 |

A pair match means identical PSC and municipality code, **not** identical legacy record/delivery post or validity. Regional-only vs production: `04454`; nationwide-only vs production: `83004`. Both omit six production codes: `83006`, `83155`, `84009`, `91931`, `93539`, `97651`. No code is invalidated by absence. There is no P.O. box, institution, or non-address assignment type in the CSV; no such coverage is confirmed. The register statute points to territorial PSC, while the postal download reviewed historically has a separate P.O. box workbook. Numeric overlap or a building occupied by an institution would not establish box or institution service. Do not copy restricted values to fill any holes.

### Historical failure cases

The retained PortalVS successor **raw** inputs were not present in the expected local research directories. No new PortalVS acquisition: use only the committed [successor diagnostics](portalvs-psc-successor-diagnostics.md) and [administrative diagnostics](psc-administrative-mapping-diagnostics.md) as comparison cohorts. The earlier **13,700 successor rows / 1,415 codes** are historical counts, not a candidate or a full set-intersection baseline here.

| Historical cohort | Both Register adries captures | What that does not resolve |
| --- | --- | --- |
| 82 originally unresolved locality/district pairs | All listed codes occur and have a coded candidate for all 82 entries | No evidence that the earlier postal locality/district assertions map one-to-one. |
| 42 later target rows (formerly one snapshot-qualified parent, one ambiguous, 40 unmatched) | All listed codes occur and have a coded candidate for all 42 rows | PSC-only coverage cannot identify the original postal row or prove a street/locality assignment. |
| 122 street-only codes; 63 incomplete in later investigation | 121/122 and 62/63 observed with coded candidates; `84009` absent from both | Does not establish every street/assignment or convert prior incomplete PSCs into complete ones. |
| Bratislava / Košice aggregate-city ambiguity | 17/17 and 22/22 boroughs distinguishable. Regional 90 / 46 pairs; nationwide 123 / 44 | No delivery post or retrospective street-to-borough crosswalk. No fan-out to all boroughs. |
| Military territorial units | All three existing geography IDs (`500267`, `518581`, `518638`) occur in both, with 2 / 2 / 1 coded pairs respectively | Not military mail or facility coverage. `99201` and exact `Kamenný Vrch` support `518581` in these captures, not both conflicting historic district contexts. |
| Kolónia and Nižné Valice | Exact Kolónia probe at `07642` has candidate `543896` only. `98252` occurs with `515795` in the regional projection, but no exact Nižné Valice label hit at that PSC | Not proof about the other old Kolónia candidate or retrospective Nižné Valice assignment. |
| Orechová Potôň-Lúky | Regional `93052` is observed under `501859`, not `555746` among the two historical candidates; exact `Lúky` probe at that PSC absent from both captures | Does not identify the legacy postal locality or overrule the historical postal/REGPJ evidence conflict. |

The [diagnostic JSON](register-adries-psc-diagnostics.json) captures per-region counts, code-level and pair-level deltas, and bounded historically named probes; it contains no addresses or pair inventory.

## API compatibility and smallest truthful decision

The current four PSC routes were inspected in the router, service, public schemas, production JSON and [OpenAPI audit](openapi-contract-audit.md):

- `GET /v1/psc/{psc}` returns a primary match, `matches` and `matchCount == len(matches)`, optionally expanding geography on each match. The existing flat grouping correction is in place. Primary order prefers a resolvable municipality, then open-ended validity, then delivery-post/name/code ordering. Invalid syntax is 400; absent from the local snapshot is 404, not legally invalid. The new occurrence relation cannot guarantee existing primary/order/match results.
- `city` equals **delivery post**, not administrative city, in all 3,101 production matches. `city`, `deliveryPost`, and `municipality` are required non-null strings. `municipalityCode`, district/region names and codes, and `validFrom`/`validTo` permit null. Production has 3,101 populated `validFrom`s and 3,101 null `validTo`s. Unknown RA dates cannot be derived from filenames or timestamps, nor does null `validTo` mean RA proved an open assignment. `municipality` is the stored postal locality label; the internal service also recognizes `municipalityName` as a fallback, not a public field on `PSCMatch`. A coded administrative municipality does not supply the postal locality.
- `GET /v1/psc` pages flat matches; filters are exact PSC and geography codes, substring delivery post/municipality name, geography-presence flag, combined with AND. Page `count` is separate from filtered `total`. `GET /v1/psc/search` matches numeric PSC prefix or diacritic-insensitive municipality/delivery-post text; removal of delivery post changes results even if field nullability is changed. `GET /v1/psc/stats` reports local record counts, multi-match codes and non-null code coverage, not national completeness. New pair counts would have a different unit.
- Response envelopes and examples advertise the partial historical static dataset, `lastUpdated` **2026-06-02**, and metadata `version: "v1"`; source registry and stats report restricted/pending PortalVS provenance. Lookup with geography uses composite source wording. The production source registry's historical outreach note is frozen in this spike; current correspondence is recorded separately. No `city` relabeling, made-up postal locality, date fabrication, empty-string sentinels, or inference from restricted data.

| Option | Consumer and product consequence | Recommendation |
| --- | --- | --- |
| A. Compatible replacement | Needs an independent, openly reusable and dated source of delivery post/locality plus comparable grouping, filters and coverage. None verified here. | Not available; do not approximate with municipality names or PortalVS fallback. |
| B. Explicit occurrence projection | Different evidence/record unit; no delivery-post filtering or validation; absence means unobserved, with suppression and source coverage documented. Nulling formerly required fields or changing search in place would break clients. | If there is demonstrated need and gates pass, propose a separately named/versioned opt-in contract, not a silent `/v1/psc` swap. No route introduced here. |
| C. Defer / exclude incompatible PSC at stable release | Existing pre-stable API remains frozen in this spike. Stable exclusion requires a compatibility notice and migration guidance for existing consumers, not silent removal. | Smallest truthful default if A is unavailable and B is not approved. |

## Privacy and storage

The in-memory candidate has only `psc`, `municipalityCode`, `districtCode`, `regionCode`. No person, residence, house number, address ID, street/part label, coordinate, or count per occurrence is emitted; the CLI only outputs aggregate diagnostics. The catalogue's personal-data declaration and correspondence do not replace a privacy review. Regionally **62 pairs have one input row; 63 lack two observed building keys**. Nationwide the corresponding counts are **83 / 84**. A building key is an in-memory within-municipality `(part, súpisné číslo)` proxy, not a verified occupancy or household count; multiple entrances/numbering domains and gaps constrain its interpretation. Even a bare relation can identify a building when joined against another source; geographic filtering, snapshots and subtraction can amplify it. Before public promotion, require a reviewed minimum building-support policy, small-area and differencing tests across proposed endpoints and releases, and a quantified suppression/coverage impact. Do not publish the small-cell list or use street/part as an output dimension.

Measured on Windows, Python 3.14.5, regional and nationwide CSVs streamed sequentially (aggregate-cardinality cap, no retained address records):

| Measurement | Result |
| --- | ---: |
| Regional normalized candidate occurrences | 3,259 |
| Regional pretty UTF-8 JSON, in memory | 388,418 bytes |
| Offline analysis of both captures (hash verification, parsing, joins, validation, reconciliation) | 18.36 s untraced |
| Python heap peak via `tracemalloc` | ~22.0 MB (97.60 s traced run) |
| Cold projection parse, cross-reference validation, and PSC index build (best of five, geography preloaded) | ~13.28 ms |
| Warm Python dictionary lookup (100k calls, same key, no HTTP) | ~0.089 µs/call |

**`JSON_CONTINUE`** for the materialized occurrence shape: well below the repository's [50 MB / 100k records / 3 s storage review triggers](../eu-funds.md). These are local prototype measurements, not end-to-end service performance. Indexed lookup is keyed by PSC, plus the cost of returning its matches; list/filter scan is linear in ~3,300 pairs if needed. No SQL, Redis, or runtime upstream work is warranted.

## Reproduction and manual refresh

1. Keep raw captures in a restricted local directory outside Git and runtime data. Use the `downloadURL` in the [acquisition manifest](register-adries-psc-acquisition.json) for each address/companion file; save it under the corresponding `filename` (the `publisherFilename` field preserves the browser name). Fetch all eight named regions and the standalone nationwide comparator, plus both consolidated CSVs and both schema documents. For a future capture, start from the official catalogue entry and its documented SPARQL endpoint, not old file IDs or file name patterns. Capture HTTP evidence and SHA-256, exact rights and provenance, and compare file vintages before review. No mailbox/authentication or third-party fallback.
2. From the repository root run `python -X utf8 scripts/analyze_register_adries_psc.py --input-dir <local-directory>`. To reproduce the dated artifact, use the checked-in manifest and the exact local bytes (if links now serve newer data the hash gate rejects them). Add `--benchmark` for timing/heap separately on stderr. The CLI writes nothing; redirect stdout only to a research location if desired. No `--write-production` mode. Review a new manifest/profile and update schema/window tests explicitly for a refresh; do not just swap hashes. Restricted inputs are comparison baselines only.
3. Check geography keys, file coverage, absence categories, changes vs prior occurrences and privacy risk; do not publish address files, preview pairs, or diagnostic row contents. Archive only provenance and curated aggregate evidence in Git; control access and retention for raw local data. Run repository checks and obtain separate scope/promotion approval before a future publish.

## Validation and freeze checks

- The offline CLI reproduced the checked-in diagnostic artifact from the exact captures (newline-normalized for Windows). The synthetic tests exercise hash/rights/profile checks, eight-region completeness and contents, encoding and strict CSV shape, malformed/missing/multiple codes, explicit identifiers and boroughs, ambiguity and conflicting parents, deduplication, deterministic output, privacy, missing delivery post, coverage accounting and no production writes.
- `python -m pytest -q -rs`: **1,585 passed, 1 skipped** (the existing optional test requires the private ŠÚ SR LSUJ capture files, not supplied in this run).
- All 15 production JSON SHA-256 values match the pre-spike working tree, including `data/sources.json` and `data/psc.json`; no Git changes under `data/`. The entire OpenAPI SHA-256 excluding only `info.version` is unchanged (`58dec2aecb5d5ac0592c763bda9b2593b9bfe9838c698761a1afe07e90f8035d` for sorted-key JSON). All 42 GET paths and IDs, `/v1`, envelope `metadata.version`, and PSC freshness remain unchanged.
- `validate_datasets.py` reports 15 datasets, 23,542 records, 0 errors and 25 existing warnings; `check_referential_integrity.py`, `check_docs.py`, `ruff check .`, `compileall`, and `git diff --check` pass. The external Windows test environment used the locked dependencies with `uvloop` omitted (unsupported on Windows) and `colorama==0.4.6` installed separately for pytest; repository dependency files are unchanged.

## Gates and next task

| Gate | Decision and exit condition |
| --- | --- |
| Acquisition | **Pass, research** — eight regional, one nationwide and four companion captures verified. Neither mailbox acquisition nor automatic refresh is needed. |
| Exact-distribution licensing | **Pass for declarations on the exact official exports** — work, database and special rights all CC0; no competing notice found. Before promotion, confirm no newer/conflicting notices or third-party exclusions and carry separate geography attribution obligations. |
| Administrative mapping | **Pass for technical snapshot joins; not a current-time certification.** Revalidate companion key sets/parents and all regional rows against the candidate release vintage; stop on conflicts or unexplained withdrawals. Prefer synchronized, publisher-dated captures or an explicit accepted undated-snapshot policy. |
| Occurrence semantics | **Pass for observed address occurrences only.** No inference of delivery post, validity, streets, coverage of a whole municipality or official postal validation. |
| Coverage | **Not passed for replacement.** Accept separate, explicitly partial occurrence coverage with reviewed losses/vintage and without unsupported non-address categories, or independently establish compatible postal coverage. |
| Privacy | **Minimization passes internally; public gate not passed.** Approve and test a small-cell/differencing policy before publication; measure remaining coverage. |
| Public API | **Not compatible.** Need open delivery/postal evidence for A, explicit consumer-facing contract approval for B, or stable exclusion under C. |
| Storage | **`JSON_CONTINUE`**, measured for the candidate prototype. No infrastructure change. |
| Production readiness | **`NO_GO_REGISTER_ADRIES_PSC`** as a replacement. It is not blocked on a manual handoff and is not authorized by reply or CC0 alone. |

**Next task (maintainer decision, not a production import):** choose between a separately scoped occurrence contract (B) and stable exclusion of the incompatible PSC surface (C) if no independent postal evidence for A is found. If B is chosen, require a synchronized or explicitly accepted snapshot policy, a reviewed disclosure/suppression rule and resulting coverage diff, attribution review, and a published contract proposal before separately approving promotion. Until then keep `/v1/psc*` and its data frozen; never blend the legacy records into the candidate.
