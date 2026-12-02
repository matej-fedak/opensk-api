# Source Licence Outreach Package

**0.23.17 geography resolution:** The maintainer supplied the 2026-11-27 16:25
ŠÚ SR response referring to the publisher's Conditions of Use. It supersedes
the awaiting-reply geography checkpoint below, not the independent Slovenská
pošta `SENT_AWAITING_REPLY` state. The [production decision](susr-geography-production-rights.md)
is based on the published terms and exact-capture review, not a bespoke grant.
No additional correspondence was sent by the agent.

This document retains outreach packages for human maintainer review and dispatch. The agent does not send emails. It pairs each open licence question with a verified contact, the retained evidence discovered during the 0.23.0 research review, and request text where applicable.

**Historical dispatch/reply checkpoint before the later geography reply was supplied:** the human maintainer sent all four original packages manually on **2026-10-11**, then follow-ups for PortalVS, telecom and elections on **2026-10-28**. NBS banks replied **2026-10-14**, ŠÚ SR elections **2026-10-30**, and PortalVS/telecom **2026-11-02**. Separate Slovenská pošta PSC and ŠÚ SR geography requests were manually sent **2026-11-05**. The ŠÚ SR geography reply received **2026-11-20** confirms technical source identity but declines questions 2–6; a follow-up was manually sent **2026-11-27** as a reply in that thread. Dates are maintainer-confirmed, day precision; specialist routing is not established. States at that checkpoint:

| Package | State |
| --- | --- |
| PortalVS (§1) | `REPLY_RECEIVED_REDIRECTED_TO_SOURCE_OWNER` (2026-11-02) |
| NBS banks (§2) | `REPLY_RECEIVED_RESOLVED` |
| Telecom regulator (§4) | `REPLY_RECEIVED_RESOLVED` (2026-11-02) |
| ŠÚ SR elections (§7) | `REPLY_RECEIVED_RESOLVED` (2026-10-30) |
| Slovenská pošta PSC | `SENT_AWAITING_REPLY` (2026-11-05; superseded by the 2026-12-01 update in §8) |
| ŠÚ SR municipality/district classifiers | `REPLY_RECEIVED_TECHNICAL_SOURCE_CONFIRMED_RIGHTS_ESCALATION_REQUIRED` (2026-11-20); follow-up `SENT_AWAITING_REPLY` (2026-11-27) |

At that checkpoint, no Slovenská pošta reply or expert-unit geography rights determination had been supplied. The later geography review above and postal reply summary in §8 supersede that chronology. No permission is inferred from dispatch, silence or the PortalVS redirect. The telecom reply resolves only its requested scope, not a formal licence or mandatory formula. No Message-ID, mail headers, delivery confirmation, exact sent/received body or competent-unit forwarding is independently archived here. Drafts are historical prepared texts, not byte-for-byte sent copies.

Related documents:

- `docs/research/source-licence-questions.md` holds the original draft question lists.
- `docs/research/source-verification-evidence.md` holds retained source evidence.
- `docs/source-compliance.md` holds the per-dataset compliance matrix.

## 1. PortalVS Classifiers 9, 10, and 42 — REPLY_RECEIVED_REDIRECTED_TO_SOURCE_OWNER

State: `REPLY_RECEIVED_REDIRECTED_TO_SOURCE_OWNER` — human maintainer states the message was sent manually on 2026-10-11 (To `helpdesk@portalvs.sk`, CC `portalvs@portalvs.sk`), followed up manually on 2026-10-28, and an institutional reply was received on **2026-11-02**. The reply directs the questions to the classifiers' listed “Zdroj”: municipalities → Štatistický úrad SR; PSC → Slovenská pošta. For districts, where PortalVS does not list a source, it identifies Štatistický úrad Slovenskej republiky as the main/legally authoritative classifier source and Register adries / Ministry of Interior as a common technical implementation route. This resolves **SOURCE_OWNERSHIP_DIRECTION**, not PortalVS redistribution rights; redirect/silence is not permission. The draft below is the prepared text, not a retained copy of the sent message. Reply evidence and the separated origin/intermediary/rights model: `source-ownership-resolution.md`.

Original affected datasets: districts, municipalities and PSC. Independently rebuilt districts and municipalities exited PortalVS in 0.23.17. `NO_GO_SUCCESSOR_PSC` still applies to the rejected PortalVS successor, not the [0.23.19 Register adries projection](register-adries-psc-production-migration.md). Identifying Slovenská pošta did not establish reuse or mapping semantics for the old data.

### Verified 2026-10-07 findings (direct verification)

1. A site banner on `ciselniky.portalvs.sk` states: "Spustili sme novú verziu číselníkov! Podpora doterajšieho systému končí 31.10.2026." The earlier scepticism about whether a hard end-of-support date existed is resolved: the deadline is real and shown on the official portal.
2. The replacement system is `ciselniky2.portalvs.sk` ("IS Číselníky"), operated by MŠVVaM SR. It exposes a REST API returning JSON/XML/CSV. The equivalent classifiers are named `slovenske-obce` (municipalities), `slovenske-okresy` (districts), and `psc-sk` (postal codes).
3. The portal copyright page states that content is reserved and available "iba k nekomerčnému použitiu" (non-commercial use only). This is the critical finding: if the non-commercial restriction applies to the classifier exports OpenSK redistributes, then downstream commercial use of OpenSK data cannot be promised, and even OpenSK's own redistribution must be confirmed.
4. Official contacts: `helpdesk@portalvs.sk` (user support) and `portalvs@portalvs.sk` (data-exchange mailbox).
5. Operator of the classifier system: Ministerstvo školstva, výskumu, vývoja a mládeže SR (MŠVVaM).

### Open questions the message must cover

- Whether classifiers 9, 10, and 42 (and their `ciselniky2` equivalents) may be reused outside the PortalVS website.
- Whether redistribution of normalized classifier data through an open-source public API is allowed.
- Whether local caching of classifier snapshots for runtime use is allowed.
- Whether transformation (JSON conversion, field normalization, filtering, derived municipality -> district links) counts as permitted use.
- Whether downstream commercial use is permitted despite the non-commercial copyright wording.
- Exact required attribution wording.
- Whether the 31.10.2026 end-of-support date also affects data availability history (i.e., whether a final snapshot export is offered).
- Whether any required notices or version identifiers must be preserved.

### Draft message (Slovak), send to helpdesk@portalvs.sk, CC portalvs@portalvs.sk

Subject: Dopyt k licenčným podmienkam číselníkov 9, 10 a 42 (Obce, Okresy, PSČ) pre opakované použitie v open-source API

```
Dobrý deň,

v rámci verejne dostupného, nekomerčného open-source projektu OpenSK API
(vyplňte URL repozitára), ktorý poskytuje slovenské
referenčné údaje cez jednotné JSON API, by som Vás chcel požiadať o
objasnenie licenčných podmienok právne súvisiacich s číselníkmi dostupnými
na portáli ciselniky.portalvs.sk a v novom systéme ciselniky2.portalvs.sk.

Konkrétne ide o:
- číselník 9 "Obce" (resp. "slovenske-obce" v IS Číselníky),
- číselník 10 "Okres" (resp. "slovenske-okresy"),
- číselník 42 "PSČ obcí SR a ČR" (resp. "psc-sk").

Prosím o zodpovedanie nasledujúcich otázok:

1. Je dovolené opakované použitie údajov z týchto číselníkov mimo portálu
   PortalVS, napríklad v open-source projekte?
2. Je dovolené redistribuovať normalizované údaje z týchto číselníkov cez
   verejné API (verejne prístupný HTTPS endpoint)?
3. Je dovolené lokálne ukladať (cache/snapshot) údaje z číselníkov pre
   beh API bez živých dotazov na PortalVS?
4. Je transformácia údajov (konverzia do JSON, normalizácia názvov polí,
   odvodenie väzieb obec -> okres) povolená?
5. Stránka autorských práv portálu uvádza použitie "iba k nekomerčnému
   použitiu". Vzťahuje sa toto obmedzenie aj na strojovo čitateľné výstupy
   číselníkov, alebo sú číselníky určené na opakované použitie bez
   komerčného obmedzenia? Môžu následní používatelia redistribuovaných údajov
   (vrátane komerčných používateľov) údaje ďalej používať?
6. Aká presná atribučná formulácia (uvedenie zdroja) sa vyžaduje?
7. Ovplyvňuje ukončenie podpory doterajšieho systému k 31.10.2026 dostupnosť
   historických údajov? Bude poskytnutý finálny export dát z pôvodného systému?
8. Existujú povinné označenia verzie číselníka alebo iné náležitosti, ktoré
   musí redistribútor zachovať?

Vopred ďakujem za odpoveď. Odpoveď použijem na aktualizáciu dokumentácie
licenčného stavu v repozitári projektu.

S pozdravom
[Meno]
```

## 2. NBS Bank-Code Directory — REPLY_RECEIVED_RESOLVED

State: **`REPLY_RECEIVED_RESOLVED`** — sent manually 2026-10-11 (To `info@nbs.sk`); institutional clarification received by the maintainer **2026-10-14** from NBS, odbor komunikácie značky NBS a inštitucionálnych vzťahov. This is real reply evidence, not inferred permission. The original mail remains private; the draft below is historical.

Dataset affected: banks; reuse resolved. The served snapshot is **v226 / effective 2026-10-08**, acquired **2026-10-15T16:23:00Z** in 0.23.8. At the 2026-10-14 reply/PR #33 checkpoint it was still v225; that historical checkpoint did not perform the later refresh. See the [production refresh evidence](nbs-bank-reuse-clarification.md#0238-production-refresh).

### Verified 2026-10-07 findings

The NBS website disclaimer (retained wording from the official NBS legal/disclaimer page): "Information published on this website may be stored, reproduced, and further used provided that the source is acknowledged and that neither the content nor other properties of the respective electronic file are modified in any way."

### Resolved by the 2026-10-14 reply

- Local storage and public open-source API redistribution are permitted with NBS attribution.
- Value-preserving CSV → JSON conversion and field renaming are permitted; transformed JSON is **not the original NBS file**. Link the source and disclose the source-column mapping.
- OpenSK-derived fields are permitted if separately labelled, not presented as NBS-supplied data. Audit: `activePartyMarker` normalizes **Payment system SIPS** and `activeParty` derives a boolean from it; neither reads NBS's **Akt. úč.** column. Detailed mapping and limitations: `nbs-bank-reuse-clarification.md`.
- Commercial downstream use is allowed under the same conditions, including downstream attribution. NBS gives no completeness/content-integrity guarantee or associated damages liability; commercial users should verify correctness.
- **MIT covers code, not NBS data**. NBS data remains under <https://nbs.sk/disclaimer-sk/> plus the clarification, not a new CC licence.
- Recommended attribution preserves NBS, converter title, actual version/effective date, original-source URL, OpenSK JSON conversion and separation of derived fields. The exact recommended sentence is not mandatory wording.
- Future refresh should retain version/effective/download dates; v225's actual download date is not established here. NBS logo/flag/symbols require separate approval and are not used.
- This bank reply does not grant blanket holiday clearance. The separate statutory holiday decision is recorded in [holiday calendar correctness](holiday-calendar-correctness.md).

### Historical questions in the dispatched package (answered above)

- Whether converting the CSV directory to JSON, normalizing field names, adding `activeParty`, and filtering inactive/non-SK rows counts as a modification under the NBS disclaimer.
- Whether redistribution of the normalized bank-code dataset through an open-source public API is allowed.
- Whether local caching of snapshots is allowed for runtime use.
- Exact required attribution wording.
- Whether downstream commercial use is allowed.
- Whether inactive rows may be redistributed with an explicit inactive marker.
- Whether any required version/effective-date notices must be preserved.

### Draft message (Slovak), send to info@nbs.sk

Subject: Dopyt k podmienkam ďalšieho použitia adresára identifikačných kódov domáceho platobného systému

```
Dobrý deň,

v rámci verejného open-source projektu OpenSK API, ktorý poskytuje slovenské
referenčné bankové kódy cez JSON API, by som Vás chcel požiadať o objasnenie
podmienok ďalšieho použitia adresára identifikačných kódov domáceho
platobného systému v SR, publikovaného na stránke Národnej banky Slovenska.

Právne upozornení webu NBS uvádza, že informácie možno uchovávať,
rozmnožovať a ďalej používať za predpokladu uvedenia zdroja a bez akéhokoľvek
upravenia obsahu príslušného elektronického súboru.

Prosím o zodpovedanie nasledujúcich otázok:

1. Predstavuje konverzia adresára z CSV do JSON formátu, normalizácia názvov
   polí a doplnenie ukazovateľa aktívneho účastníka "úpravu" v zmysle právneho
   upozornenia?
2. Je povolená redistribúcia takto normalizovaného datasetu cez verejné
   open-source API?
3. Je povolené lokálne uloženie snapshotu adresára pre potreby behu API?
4. Aká presná atribučná formulácia sa vyžaduje?
5. Je dovolené následné komerčné použitie koncovými používateľmi?
6. Je dovolené redistribuovať aj neaktívne riadky explicitne označené ako
   neaktívne?
7. Existujú povinné verziové označenia alebo oznamy o dátume účinnosti, ktoré
   musia byť zachované?

Vopred ďakujem za odpoveď, ktorú použijem na doplnenie licenčnej dokumentácie
projektu.

S pozdravom
[Meno]
```

## 3. Statutory holidays — separate legal basis, NBS corroboration only

State: `DIRECT_CONTACT_MAY_NOT_BE_NECESSARY`.

Dataset affected: holidays; the former 2024–2026 curated seed was replaced in
0.23.13 by **112 statutory dates across 2024–2030**, with separate state-holiday
and day-of-rest flags. **Act 241/1993 Z. z. via official Slov-Lex is the primary
generation basis; NBS is corroboration only**, not a copied source file or a
bank-reply extension. See [holiday calendar correctness](holiday-calendar-correctness.md)
for retained law versions, exceptions, verification date and future-law limits.

Historical outreach reasoning (0.23.0, not the current generation basis):

- Holiday dates are facts, not a creative dataset; the NBS disclaimer explicitly permits storage, reproduction, and further use with attribution and without modification of the reproduced file.
- The OpenSK holiday JSON is a curated list of dates cross-checked against Act 241/1993 Z. z.; it does not reproduce an NBS file verbatim.

Historical evidence-retention recommendations:

- Retain the exact NBS disclaimer wording and source URL in `docs/research/source-verification-evidence.md` (exact quote above in section 2 is the same disclaimer).
- Retain the Act 241/1993 Z. z. reference (© Slov-Lex legal text; see section 5 for the legal-text copyright position).
- Keep attribution "National Bank of Slovakia holidays page and Act 241/1993 Z. z." in docs and dataset metadata.

The 2026-10-14 bank-directory reply (section 2) does not expressly cover holidays.
The separate statutory evidence and 0.23.13 promotion supersede the seed-era
NBS-plus-law attribution recommendation above; they do not infer NBS permission.

## 4. Telecom Regulator Phone-Area Workbook — REPLY_RECEIVED_RESOLVED

State: `REPLY_RECEIVED_RESOLVED` — human maintainer states the message was sent manually on 2026-10-11, a follow-up was sent manually on 2026-10-28, and the regulator's substantive reply was received on **2026-11-02** from Ing. Marián Jurkovič, Úrad pre reguláciu elektronických komunikácií a poštových služieb. For the publicly available Slovak telephone-area data on the exact source page below, it states: “verejne dostupné údaje … je možné použiť v zmysle nižšie požadovaného.” The retained draft/request scope below is the basis for mapping that answer. This is direct institutional reuse clarification, not a newly named CC/MIT/open-data licence. Exact scope, non-answers and conservative attribution: `telecom-reuse-clarification.md`.

Dataset affected: phone areas (complete imported; candidate 1.0 scope; 3 unmatched source municipality rows remain). Production workbook-derived data remains unchanged; resolving reuse does not itself justify a refresh.

### Verified 2026-10-07 findings

- The retained machine-processable workbook (`30.xls`, `List1` sheet) states that the data are "údaje určené na ďalšie spracovanie zo strany prijímateľa" (data intended for further processing by the recipient). This is a positive reuse signal for processing, but it does not explicitly address public redistribution or commercial downstream use.
- Verifiable contacts: data owner `marian.jurkovic@teleoff.gov.sk` (workbook publisher, Ing. Marián Jurkovič); legal questions `legal@teleoff.gov.sk`.

### Open questions the message must cover

- Whether the "ďalšie spracovanie" statement includes redistribution of normalized municipality-to-primary-area mappings through an open-source public API.
- Whether local caching of workbook snapshots is allowed for runtime use.
- Whether downstream commercial use is allowed.
- Exact required attribution wording.
- Whether version/update-date notices must be preserved.
- Whether partial or derived mappings (for example local municipality-code joins) are permitted.

### Draft message (Slovak), send to marian.jurkovic@teleoff.gov.sk, CC legal@teleoff.gov.sk

Subject: Dopyt k podmienkam ďalšieho použitia a redistribúcie údajov o mapovaní obcí na primárne telefónne obvody

```
Dobrý deň,

v rámci verejného open-source projektu OpenSK API redistribuujem cez JSON API
mapovanie slovenských obcí na primárne telefónne obvody, vytvorené z Vami
publikovaného strojovo spracovateľného súboru (30.xls, hárok List1).

Súbor uvádza, že ide o "údaje určené na ďalšie spracovanie zo strany
prijímateľa". Prosím o objasnenie rozsahu tohto povolenia:

1. Zahŕňa "ďalšie spracovanie" aj redistribúciu normalizovaných údajov cez
   verejné open-source API?
2. Je dovolené lokálne uloženie snapshotu súboru pre potreby behu API bez
   živých dotazov na stránky úradu?
3. Je dovolené následné komerčné použitie údajov koncovými používateľmi API?
4. Aká presná atribučná formulácia sa vyžaduje?
5. Existujú povinné oznamy o verzii alebo dátume aktualizácie, ktoré musia
   byť pri redistribúcii zachované?
6. Sú dovolené odvodené väzby (napr. priradenie lokálnych kódov obcí, okresov
   a krajov k riadkom mapovania)?

Vopred ďakujem za odpoveď, ktorú použijem na doplnenie licenčnej dokumentácie
projektu.

S pozdravom
[Meno]
```

## 5. Slov-Lex Legal Text (Vehicle Registration District Codes) — CONTACT LIKELY NOT NECESSARY

State: `DIRECT_CONTACT_MAY_NOT_BE_NECESSARY`.

Dataset affected: vehicle registration codes (historical/reference; candidate 1.0 Yellow).

### Verified 2026-10-07 findings

The current Slovak Copyright Act is zákon č. 185/2015 Z. z. (Autorský zákon). Section 5 contains lettered (not numbered) exclusions. Section 5 písm. b) excludes copyright protection for, among other things:

- "text právneho predpisu, úradné rozhodnutie alebo súdne rozhodnutie, technická norma, ako aj spolu s nimi vytvorená prípravná dokumentácia a ich preklad, bez ohľadu na to, či spĺňajú podmienky podľa § 3 ods. 1"

Vyhláška MV SR č. 9/2009 Z. z. (§ 36 ods. 2), the source of the historical vehicle registration district abbreviations, is a legal text within this exclusion. Conservatively recorded: direct contact is likely not necessary for a small factual reference table extracted from the legal text, but attribution to Slov-Lex and the regulation should be retained and, if doubt remains, the fallback contact is `helpdesk@slov-lex.sk`.

### Retention requirements even without an email

- Attribute Slov-Lex and Vyhláška MV SR č. 9/2009 Z. z. in docs and dataset metadata.
- Retain the exact § 5 písm. b) wording and statute number in `docs/research/source-verification-evidence.md`.
- Keep the conservative wording in docs: the dataset is historical/reference only and must not be presented as current plate lookup.

## 6. Sources Verified During 0.23.0 As Already Adequately Licensed (no outreach)

These are recorded so the compliance matrix can move from "terms page identified" to "retained evidence on file":

- Eurostat LAU/NUTS correspondence tables: Eurostat reuse policy confirms Creative Commons Attribution 4.0 (CC BY 4.0). Exact retained wording belongs in the evidence doc; attribution to Eurostat retained in docs and metadata. Regions therefore remain Yellow until the evidence entry is written, not because the licence is unknown.
- TED / Publications Office of the EU: TED reuse terms confirm that TED data "can be freely reused, for commercial or non-commercial purposes" and TED metadata are published as CC0, subject to the TED legal notice and source attribution. Exact wording retention is the remaining step for the procurement Yellow row.
- MŠVVaM school facility aggregate CSV: source page lists "Creative Commons BY" without a version number. This is a minor ambiguity only; attribution to MŠVVaM SR is retained. Optional: resolve the exact CC BY version from the dataset's DCAT metadata before a follow-up email; do not block on it.

## Dispatch Checklist

1. ~~Send section 1 (PortalVS) first~~ — done 2026-10-11; follow-up 2026-10-28; reply 2026-11-02 is `REPLY_RECEIVED_REDIRECTED_TO_SOURCE_OWNER`, not PortalVS reuse approval. Districts/municipalities remain unresolved while PortalVS-derived; PSC now requires source-owner clarification from Slovenská pošta before any reuse upgrade.
2. ~~Send section 2 (NBS banks) and section 4 (telecom)~~ — done 2026-10-11. NBS banks resolved 2026-10-14; telecom resolved by direct regulator reply 2026-11-02 within the exact requested scope; elections resolved by reply received 2026-10-30.
   Both new source-owner requests (§8 Slovenská pošta PSC and §9 ŠÚ SR geography)
   were manually sent by the maintainer on 2026-11-05: `SENT_AWAITING_REPLY` for
   each, with no reply or permission inferred. The agent sent no correspondence.
3. After each reply, update `docs/source-compliance.md`, `docs/research/source-verification-evidence.md`, and `data/sources.json` in the same commit so they stay aligned.
4. Retain the exact sent message text and received replies under `docs/research/` (redact personal email addresses before committing, if desired). The exact sent bodies are currently retained privately by the maintainer, not in this repository.
5. If no reply arrives within a reasonable interval, record a follow-up date in `docs/verification-backlog.md` rather than letting the item go stale.

## What Not To Do

- Do not send any of these messages automatically from CI, scripts, or agent tooling.
- Do not remove `Source/licence verification pending.` warnings before a reply or retained evidence exists.
- Do not present the 31.10.2026 PortalVS deadline as an emergency removal trigger; the correct response is outreach plus a mirrored-snapshot contingency (see `docs/research/roadmap-council-notes.md`, contested item on removal order).
- Do not claim official endorsement from any of these institutions.

## 7. NRSR2023 Elections — REPLY_RECEIVED_RESOLVED

State: `REPLY_RECEIVED_RESOLVED` — the human maintainer confirms the institutional reply was received **2026-10-30**, after the 2026-10-11 request and 2026-10-28 follow-up. Election-table CC BY 4.0 applicability, local storage, transformation, public API redistribution and downstream commercial reuse are confirmed. Attribution, modification disclosure and non-endorsement are required. **Automated downloading remains prohibited; MANUAL_OFFICIAL_DOWNLOAD_ONLY.** Summary and evidence boundary: `elections-reuse-clarification.md`. The draft below remains a historical prepared text, not a retained copy of the sent message. The maintainer subsequently supplied the five manual production inputs on 2026-10-31; acquisition time is explicitly approximate-minute, not invented exact precision. See `../elections.md` for the separate production acquisition and reconciliation.

Verified **2026-10-11**: `https://volby.statistics.sk/nrsr/nrsr2023/sk/kontakty.html` lists `info@statistics.sk` as Informačný servis and `volby@statistics.sk` as Obsahový správca a technický prevádzkovateľ. These are verified public contacts, not an inferred licensing-officer address.

To: `info@statistics.sk`; CC: `volby@statistics.sk`.

Historical evidence: `docs/research/elections-source-licence.md`. The 2026-10-30 reply resolves election-subdomain coverage and approves manual official downloads followed by offline processing; it does not lift the automated-download prohibition. Current evidence: `docs/research/elections-reuse-clarification.md`.

Evidence retention: the maintainer retains the sent message and any dated reply privately, including the responding institution, named files, licence scope, acquisition permission and attribution conditions. Add exact relevant wording and its date to `source-verification-evidence.md`; redact personal contact details before publishing. Human-dispatched 2026-10-11 per the dispatch-status note at the top of this document; a draft is not permission and a sent request is not an approval.

Subject: NRSR2023 — potvrdenie CC BY 4.0 a povoleného spôsobu získania a opakovaného použitia agregovaných výsledkov

```text
Dobrý deň,

pripravujem výskumný prototyp verejného open-source projektu OpenSK API
(vyplňte URL repozitára), ktorý má sprístupňovať slovenské verejné údaje
cez jednotné JSON API. Volebné údaje zatiaľ do produkčného API nezaraďujeme.

Chcel by som si overiť podmienky pre definitívne výsledky volieb do NR SR
2023 z oficiálneho zdroja:
https://volby.statistics.sk/nrsr/nrsr2023/sk/subory_na_stiahnutie.html

Zamýšľaný rozsah je obmedzený na agregované výsledky (účasť, počty a podiely
hlasov pre politické subjekty a mandáty), zoznam politických subjektov
a volebné územné členenie. Neplánujeme preberať zápisnice volebných komisií,
podpisy, grafické prvky ani osobné profily kandidátov či údaje o voličoch.

Všeobecné podmienky ŠÚ SR na stránke
https://slovak.statistics.sk/wps/portal/ext/aboutus/webpage/terms/
uvádzajú povolenie šírenia a komerčného využívania informácií a licenciu
Creative Commons Attribution License (cc-by) 4.0. Súčasne výslovne zakazujú
používanie robotov, pavúkov a podobných nástrojov na zhromažďovanie
a sťahovanie dát. Preto si nechcem domýšľať rozsah povolení ani výnimky.

Prosím o potvrdenie:

1. Vzťahuje sa CC BY 4.0 aj na uvedené CSV/ODS/XLSX tabuľky NRSR2023
   zverejnené na subdoméne volby.statistics.sk, vrátane zoznamu politických
   subjektov a volebného územného členenia? Existujú výnimky pre konkrétne
   tabuľky alebo práva tretích strán?
2. Je podľa týchto podmienok dovolené lokálne uložiť snapshot, previesť CSV
   do JSON, normalizovať názvy polí, filtrovať tabuľky a odvodiť agregované
   ukazovatele, pričom úpravy a odvodené hodnoty budú zreteľne označené?
3. Je dovolené takto spracované údaje redistribuovať cez verejné API
   a zverejniť dátový snapshot alebo malú dátovú testovaciu vzorku vo
   verejnom open-source repozitári s oddeleným označením dátovej licencie?
   Zahŕňa povolenie aj následné komerčné použitie používateľmi API?
4. Vzťahuje sa zákaz robotov a podobných nástrojov aj na jednorazové
   skriptované stiahnutie výslovne ponúkaných CSV/ZIP súborov a prípadnú
   kontrolu ich aktualizácií? Ak áno, prosím o odporučenie povoleného postupu
   (napr. manuálne stiahnutie a následné offline spracovanie) alebo
   oficiálneho strojového rozhrania a jeho prevádzkových podmienok.
5. Akú presnú atribúciu a odkazy, označenie úprav, dátumu/verzie a prípadné
   upozornenia na zodpovednosť máme zachovať v API, dokumentácii a repozitári?

Navrhujeme uvádzať zdroj „Štatistický úrad Slovenskej republiky — Voľby do
Národnej rady Slovenskej republiky 2023, definitívne výsledky“, odkaz na
originálnu stránku a CC BY 4.0, opis našich úprav a výslovné upozornenie,
že projekt nie je podporovaný ani schválený Štatistickým úradom SR.

Ak tento dopyt patrí inému útvaru, prosím o jeho postúpenie alebo kontakt
na príslušné pracovisko. Odpoveď použijeme ako podklad pre dokumentáciu
licenčného stavu projektu; pred prípadným zverejnením odpovede odstránime
osobné kontaktné údaje.

Ďakujem za objasnenie.

S pozdravom
[Meno]
```

## 8. Slovenská pošta PSC — alternative recommended, no public postal-database grant

**2026-12-01 — `REPLY_RECEIVED_ALTERNATIVE_SOURCE_RECOMMENDED`.** The maintainer
provided excerpts of a substantive response. It accepts internal local storage
and snapshots of Slovenská pošta files, but cautions about public distribution of
all or a substantial part, standalone sale, or a competing public database.
That is not approval for the OpenSK public API, repository snapshot or commercial
downstream use of the postal operator's own database. The reply recommends MV SR
Register adries for redistribution and commercial use and describes it as CC0
1.0; this is a lead, not an MV SR grant or permission for PortalVS bytes. Exact
CC0 declarations for the acquired files were independently checked in the national
catalogue; see the [separate decision](register-adries-psc-feasibility.md). No
original email/headers were available to verify sender identity, authority or
timestamp beyond the maintainer-supplied date; no full private message is retained
here and no new correspondence was sent.

Historical checkpoint: **`SENT_AWAITING_REPLY` — 2026-11-05**. The maintainer confirmed manual
dispatch of the new PSC source-owner clarification. The agent
did not send correspondence. Prepared Slovak text, official contact route and
rights/acquisition/admin-mapping scope: `slovenska-posta-psc-outreach.md`.
No delivery confirmation, Message-ID, receipt or reuse permission is claimed.
`PSC_RIGHTS_PENDING`, `NO_GO_SUCCESSOR_PSC`, `MAPPING_PARTIAL`,
`CONTRACT_CLARIFICATION_REQUIRED` and `NO_SOURCE_READY` remain unchanged;
production remains partial, high-risk and frozen.

## 9. ŠÚ SR municipality/district classifiers — technical reply; rights escalation

Current state: **`REPLY_RECEIVED_TECHNICAL_SOURCE_CONFIRMED_RIGHTS_ESCALATION_REQUIRED`**,
received **2026-11-20**. LSUJ1/0024 and LSUJ2/0025 are directly confirmed, but
the responding unit declined questions 2–6. The maintainer manually sent a
follow-up in the same thread **2026-11-27**, **`SENT_AWAITING_REPLY`**; the
competent recipient/forwarding remains unverified. No agent correspondence or
rights approval. Details and follow-up scope: [clarification](susr-geography-clarification.md)
and [rights review](susr-geography-rights.md).

The paragraphs below preserve the original 2026-11-05 dispatch checkpoint;
their pending-original-reply state is superseded by the current state above.

State: **`SENT_AWAITING_REPLY` — 2026-11-05**. The maintainer confirms manual
dispatch of the separate direct classifier/reuse clarification; reply is
pending. The agent did not send correspondence. This is not the already-resolved
NRSR2023 election request. No delivery confirmation, Message-ID, receipt, exact
sent body or new permission is claimed from dispatch.

The request concerns the exact authoritative municipality and district
classifiers; applicability of ŠÚ SR CC BY 4.0 terms to those files; local storage;
CSV/XML → JSON transformation; public API redistribution; commercial downstream
reuse; attribution; allowed acquisition method; identifier stability;
municipality → district/region relationships; and special rows, city parts and
military units. The scope is maintainer-confirmed, not a reconstructed verbatim
sent message.

The completed 0.23.15 classifier/terms/provenance research remains valid.
`CL000024` / `0024` (districts) and `CL000025` / `0025` (municipalities) remain
candidates. `NO_GO_SUSR_GEOGRAPHY_REPLACEMENT` / `MANUAL_SOURCE_FILES_REQUIRED`
remains due to absent exact manually supplied production bytes and deterministic
79/2,927 reconciliation, not a new reply-waiting technical blocker. Current
PortalVS-derived production, unresolved PortalVS redistribution and dataset
freshness stay unchanged. Evidence: `source-ownership-resolution.md` and
`source-verification-evidence.md`. No automatic compliance milestone is queued.
