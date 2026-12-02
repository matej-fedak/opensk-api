# 0.23.19 — Register adries PSC production migration

**2026-12-01 · `REGISTER_ADRIES_PSC_PRODUCTION` · `JSON_CONTINUE`.** The maintainer approved replacing the existing pre-1.0 PSC contract, not keeping two APIs or redistributing the legacy directory. The [0.23.18 no-go](register-adries-psc-feasibility.md) remains the verdict for a drop-in replacement of delivery-post semantics. This change serves **3,258 observed code–municipality pairs, 1,414 postal codes, 2,927 units, 79 districts and eight regions**, including all 39 boroughs and all three reviewed military territorial units. It is not a national postal directory.

## Canonical snapshot and provenance

Verified the retained candidate manifest and all 13 files; reran the analysis against the exact frozen legacy bytes and reproduced the 0.23.18 findings. Both candidate captures have the same strict UTF-8 semicolon schema and published “valid addresses” description, no row validity or dated effective fields, and resolve 2,927/2,927 administrative tuples through the coded MV SR companion files and reviewed ŠÚ SR LSUJ1/LSUJ2. The [acquisition manifest](register-adries-psc-acquisition.json) records exact download URLs, hashes, HTTP evidence and dataset catalogue dates. The dataset metadata revision of 2026-08-21 is not a generation, publication or assignment date. Exact generation and publication dates and pipeline equivalence are unverified.

| Source | Filename tags | Address rows | Blank PSC | Codes | Pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Eight regions, before scope review | Seven August 2026, Trenčiansky April 2026 | 1,745,787 | 442 | 1,415 | 3,259 |
| Nationwide comparator | April 2026 | 1,739,536 | 401 | 1,415 | 3,288 |
| Selected production projection | Eight regional files; one explicit special-purpose exclusion | — | — | 1,414 | 3,258 |

The region set has 10 region-only and 39 nationwide-only pairs (3,249 shared); the sole code-only differences are `04454` and `83004`, respectively. The [discrepancy artifact](register-adries-psc-discrepancies.json) retains exact pair differences without address data. Of the 39 nationwide-only pairs, 35 are in Bratislavský kraj. Comparing address identifiers privately, the Bratislavský captures have 8,708 common identifiers with a changed PSC field and the same administrative tuple, none with a changed district or municipality, 1,121 identifiers in the regional delivery only and 73 in the nationwide delivery only. The standalone Trenčiansky file and its nationwide slice are identical row-for-row. Thus the differences are primarily source content changes, not a join artifact; exact causes (assignment corrections, new/retired records or publication workflows) remain unverified. No later effective date is inferred from filenames.

**Canonical input: the eight named regional distributions, with one file per region.** Seven show stronger evidence of a later export cycle, the April Trenčiansky delivery corroborates exactly, and the large Bratislava pair changes trace back to source PSC values rather than changing geography. This is a geographically complete, internally coherent *collection of file snapshots*, not one synchronized national instant. More pairs in the nationwide delivery does not make it more accurate. Never union, substitute or backfill from the nationwide comparator, postal operator or PortalVS. Reconsider the preference on new publisher evidence, not on row count. The sparse, nationwide-only `83004` is also in the November special-purpose table; it is not evidence that the region set omits a territorial code.

## Discrepancy investigation

Compared the 2026-06-02 legacy PortalVS snapshot with both MV SR exports and the operator's [official PSC download](https://www.posta.sk/files/6811e10125b182cd7cd9e3a9/postove-smerovacie-cisla-na-stiahnutie.zip), linked from its [PSC page](https://www.posta.sk/psc). The latter was acquired 2026-12-01 21:53:31 UTC HTTP response date, `PSC_2026_11_26.zip`, 732,190 bytes, SHA-256 `cd358a9a4ec71ab0425644da49ab13ffcf3c9f8518dd7c6c1f22554740568cd6`. The November date is the publisher filename tag; no assignment effective date is inferred. `O` below means `OBCE.xlsx` sheet `obce`; `D` means `detail SČ`; `U` is `ULICE.xlsx` sheet `ulice`; `P` means `POBoxy.xlsx` sheet `PSČ_POBOXov`. Checked official workbook observations and dated change/closure sheets; targeted official-domain searches did not establish the dates or reasons for individual withdrawals. No scraping and no copied street, box customer, or address details. Postal evidence is **comparison and out-of-scope adjudication only**; no postal operator value is contributed to production.

### Six legacy codes not observed in either Register adries capture

| PSC / historical municipality | Official November evidence | Classification and effect |
| --- | --- | --- |
| `83006` / Bratislava–Nové Mesto | P683 uses the code with the territorial type for box addressing; no O/D/U occurrence found. | **Unresolved physical occurrence.** High confidence in source type and workbook observation, no conclusion that the code was discontinued or exclusively for boxes. Not a directory coverage promise. |
| `83155` / Bratislava–Rača | No hit in O/D/U/P or change/closure tabs. | **Unresolved historical code.** No authoritative dated withdrawal or reassignment found; absence only. |
| `84009` / Bratislava–Devínska Nová Ves | U1182/1841 retain territorial street assignments under Bratislava; P797 also marks territorial. | **Confirmed territorial postal listing; unobserved by RA.** High confidence in the listing, not proof of the specific cadastral borough or an omitted matching registered address at the RA capture date. Genuine difference from a full postal directory. |
| `91931` / Jaslovské Bohunice | No exact O/D/U/P or change/closure hit; O917 lists `91930` for the municipality, observed in both RA captures. | **Unresolved historical assignment.** Legacy name points to a specific institution, not proof of a current special code. No verified discontinuation date. |
| `93539` / Kalná nad Hronom | P1797 labels it `špecifické`, not listed in territorial O/D/U; O953 lists `93532` for the municipality, present in RA. | **Special-purpose non-address scope.** High confidence in the operator classification; not a territorial coverage loss. |
| `97651` / Horná Lehota (Brezno) | No O/D/U/P or change/closure hit; current O680 lists `97681`, observed in RA for that administrative unit. | **Unresolved historical assignment.** High confidence in the alternative observation, not in why or when the old code ceased to appear. |

### Nineteen missing legacy associations

Every row below existed in PortalVS and is absent as that exact pair from **both** RA captures. “Alternative” means independent corroboration of a different observed association, not proof the old pair was ever correct or has formally been reassigned. Evidence is dated and linked above; municipality/district/region identifiers are in the [artifact](register-adries-psc-discrepancies.json).

| Legacy PSC / municipality ID | November evidence / assessment |
| --- | --- |
| `02356` / `509159` Čierne | O351 corroborates alternative `02313`; O1423 associates old code with Makov. **Alternative corroborated; historical cause unknown.** |
| `04414` / `521370` Geča | O566 `04410`; O301/597 other localities at old code. **Alternative corroborated.** |
| `05313` / `543586` Spišské Tomášovce | O2276 `05201`, O16/1285 other localities at old code. **Alternative corroborated.** |
| `07642` / `528188` Boťany | O166 `07643`; O167 separately lists Kolónia under a postal label. RA retains `07642` in a different administrative unit. **Postal/administrative distinction; no retrospective crosswalk.** |
| `08001` / `525014` Petrovany | O1843 `08253`; `08001` retained for other localities in O/U. **Alternative corroborated.** |
| `08215` / `559971` Lipníky | O1308 `08212`; O817 associates old code with Chmeľov. **Alternative corroborated.** |
| `83000` / `529354` Bratislava–Rača | P630 and U retain territorial code (U uses Bratislava city label); newer RA retains code in another borough. **Borough attribution unresolved; no city-wide inference.** |
| `83006` / `529346` Bratislava–Nové Mesto | See code assessment above. **Unresolved occurrence.** |
| `83155` / `529354` Bratislava–Rača | See code assessment above. **Unresolved historical code.** |
| `84009` / `529371` Bratislava–Devínska Nová Ves | See code assessment above. **Postal-domain difference, specific RA omission not proven.** |
| `90848` / `504351` Gbely | O564 `90845`; O565 separately lists Cunín at old code. **Postal locality present; matching administrative address occurrence unresolved.** |
| `91931` / `507156` Jaslovské Bohunice | See code assessment above. **Unresolved historical assignment.** |
| `92523` / `503797` Hrubá Borša | O782 `90050`, O928 old code with Jelka; postal district columns not used for mapping. **Alternative corroborated.** |
| `93035` / `501719` Kútniky | O1218 `92901`, O1524 old code with Michal na Ostrove. **Alternative corroborated.** |
| `93052` / `501590` Horná Potôň | O684 `93036`; O1770/U distinguish Orechová Potôň at old code. **Postal/administrative difference; historical Lúky conflict not adjudicated.** |
| `93401` / `502332` Hronské Kľačany | O779 `93529`; O1190/D96 and U show other localities at old code. **Alternative corroborated.** |
| `93539` / `502413` Kalná nad Hronom | See code assessment above. **Special-purpose non-address scope.** |
| `97401` / `509019` Staré Hory | O2299 `97602`, O/U old code serves other places. **Alternative corroborated.** |
| `97651` / `508624` Horná Lehota (Brezno) | See code assessment above. **Alternative corroborated; withdrawal not established.** |

April nationwide additionally lacks `94614` / `501344` Sokolce; the newer regional file independently observes it, not evidence of a PortalVS fallback. None of the 19 constitutes evidence that RA silently lost an identified registered address at a certified date. Remaining discrepancies constrain any claim of postal-directory equivalence but do not invalidate the observation contract.

### 177 additional pairs

Full automated validation: exact source tuple → MV SR coded crosswalk → independently reviewed geography, 0 unmatched/ambiguous tuples or conflicting geography; 168 of the 177 are corroborated by the April nationwide file. They occur across all eight regions. Five reused codes cross a region boundary relative to the legacy code's region set; all five exist independently in both cuts. The postal workbook corroborates `90501` / Záhorie explicitly (O2845) and `96801` / Tekovské Nemce in detail (D134); for `03242` it names the Podbanské postal locality alongside other localities (D158), not a general administrative crosswalk. `03401` / Vranov nad Topľou and `05801` / Partizánske are **unresolved source anomalies**: the available postal controls list other municipalities, not these pairs. The RA labels and coded administrative parents match; repeated observation of an RA value is not independent postal validation. Keep them as observed occurrences, not confirmed assignments; reevaluate on subsequent capture or publisher correction.

Of the nine additional pairs not corroborated by nationwide, one is `04454` / `599841`; P1489 positively classifies that code as special-purpose, with no territorial entry in O/D/U. Exclude that exact pair as a **scope conflict**, not because of low support; this does not add any postal-operator values. The other eight remain observed and structurally valid, not declared newly assigned. Final production adds 176 pairs versus legacy and retains 3,082 in common; 19 legacy pairs and six legacy codes are absent, with no newly published PSC code relative to the legacy baseline.

## Privacy decision

Reviewed the public shape, not just the email or licence. The 63 sparse pairs in the regional source are a review cohort, not a suppression rule or a count of houses/households. They are territorial geography facts at municipal/borough resolution: the output contains only the code and administrative associations, all other labels are official geography, and it reveals neither the source count nor whether the occurrence is sparse. For this output, no additional attribute about an occupant, household, or person can be read from the record. Many such assignments are independently public as postal facts, but this was not established for every sparse pair and is not the basis for release. External address data plus local knowledge can narrow a candidate property; repeated snapshots can establish an occurrence changed, not who caused it or whether anyone lives there. Do not publish address-level, building support, geolocation, street, locality-part or longitudinal diagnostics that would amplify linkage; assess materially different scope again. No minimum-building suppression: it would make true observations depend on an undocumented occupancy proxy. The sole removal is the independently adjudicated scope conflict described above. Keep the official raw exports and the comparison ZIP private and outside Git.

## API changes and migration guidance

| Surface | Through 0.23.18 | From 0.23.19 |
| --- | --- | --- |
| Lookup, list and search items | Postal locality and required delivery labels, nullable geography, assignment dates | Administrative municipality and non-null linked geography. `city`, `deliveryPost`, `validFrom` and `validTo` removed, not null placeholders. `country` unchanged. |
| Lookup ordering | Legacy resolvability/validity/post order | Increasing `municipalityCode`; the top-level duplicate of the first match is for convenience, never postal priority. `matchCount == len(matches)`; `include=geography` expands every match. |
| Collection | Geography filters and delivery-post substring | `psc`, `municipalityCode`, `districtCode`, `regionCode`, `municipalityName`, `hasGeography` still supported (AND); `hasGeography=false` is empty. Removed `deliveryPost` explicitly returns 400. |
| Search | Postal prefix or municipality/delivery-post text | Postal prefix or administrative municipality substring, case and diacritics ignored. No postal-office text search. |
| Statistics, errors, metadata | Local legacy counts and provenance | Counts unique observed pairs, `coverage: "partial"`, source credits, acquisition date. Malformed input still 400; 404 means unobserved, not invalid. |

Regenerate typed clients from OpenAPI; remove reads of the four retired fields and remove delivery-post filters. Use `matches` if a code maps to more than one municipality; use `GET /v1/psc?municipalityCode=528595` for the inverse lookup. Applications that need delivery-office routing, P.O. boxes, date-effective lookup or address validation should use a separately authorized postal service, not `municipality` as a substitute. Retain `psc` as a string. Existing paths and operation IDs, 42 GETs, cache policies, `/v1`, envelope and `metadata.version: "v1"` are retained. The PSC snapshot/Last-Modified advances to acquisition day 2026-12-01, not data effective date.

## Refresh, rollback and PortalVS exit audit

1. Download documented regional and companion files into a controlled directory outside Git; refer to the exact [manifest](register-adries-psc-acquisition.json). The importer verifies its reviewed manifest hash, exact source hashes, strict schema, reviewed geography hashes, complete region set, no ambiguous/invalid joins or malformed nonempty PSC cells, and the scope decision. It does not need the nationwide comparator or either restricted baseline.
2. Run `python -X utf8 scripts/import_register_adries_psc.py --input-dir /path/to/capture` (dry run), then explicitly add `--stage`. It creates `data/generated/register-adries-psc/psc.json` atomically and refuses an existing stage. Review additions, removals and changed area codes. For a new capture, review updated rights, hashes, vintages, crosswalk and exclusions in code and manifest rather than bypassing the gates. The 0.23.18 analyzer still reproduces its historical results with `--legacy-baseline` pointing to the exact private old file.
3. Validate the candidate with the geography and source registry in a temporary data directory, copy the validated bytes into the checked-in production snapshot in a reviewable change, and update the PSC source registry, metadata, fixtures and tests together. On failure before promotion the production file stays untouched. For subsequent refresh rollback restore the previous **approved Register adries** snapshot and matching provenance together; never restore the restricted legacy directory as a fallback.

The runtime reads only the new local occurrence array and approved geography; it rejects the old keyed schema. No lookup, defaults, alias tables, frozen records, examples, or refresh inputs use PortalVS. The older PSC tools cannot overwrite `data/psc.json`; the old paired PortalVS geography importer cannot promote to the active tree. Compatibility IDs are the reviewed independently reconstructed LSUJ IDs, not copied PortalVS values. Historical sources, findings and Git commits are retained; `NO_GO_SUCCESSOR_PSC` is unchanged for the rejected PortalVS migration. Green applies **only to this reviewed projection**. Keep exact [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) occurrence provenance and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) administrative-geography attribution and transformation notices distinct. The institutional reply is not a rights grant for the postal operator's database.

## Verification

- The offline importer reproduced the **431,532-byte** production file byte-for-byte (SHA-256 `41e265efcafbb2b248484a82edbd3b04d3d2d74ac96ff465a9b3297a263264ab` on canonical LF bytes). The local run took 8.70 s to rebuild; cold runtime load including shape validation, geography label resolution and indexing took about 37 ms. The historical analyzer also reproduced the original diagnostic artifact without accessing the new snapshot for comparison.
- **13 unrelated production JSON files are byte-identical**. Only `data/psc.json` and the PSC entry in `data/sources.json` changed. OpenAPI comparison retained all 42 paths and operation IDs, with changes only to the four PSC operations and source catalogue examples. Only PSC models changed. Source catalogue collection and PSC source-detail freshness advance together; unrelated source details retain their prior dates.
- `pytest`: **1,590 passed, 1 skipped** (optional exact private ŠÚ SR source files not supplied). Validation: 15 datasets, 25,380 records, 0 errors, 21 warnings including the intentional partial PSC coverage warning. Referential integrity, Markdown links, Ruff, compilation and `git diff --check` all passed. A local Uvicorn smoke run with rate limiting enabled passed **47 checks**. `pip check` and the hash-locked runtime dependency audit passed; the local environment audit also passed after updating its bootstrap pip, without changing repository dependency files.
- Tested on Windows/Python 3.14.5 with the Windows-compatible lock installation from the feasibility spike. Ubuntu/Python 3.12.16 GitHub CI was not run locally (no Linux/WSL runner) and no branch was pushed to trigger it.

**Release implications:** the PortalVS production redistribution blocker is closed by removing the dependency, not by licensing the historical data. Existing consumer guidance and pilot validation remain necessary. No merge, deployment, release or 1.0 readiness claim.
