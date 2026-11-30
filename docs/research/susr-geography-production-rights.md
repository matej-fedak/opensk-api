# ŠÚ SR LSUJ1 / LSUJ2 — production reuse decision

**Decision: `CC_BY_4_0_APPLICABLE_TO_REVIEWED_LSUJ_PROJECTION`.** This is an
OpenSK evidence-based application of the publisher's public terms to the
specific November 27, 2026 captures and the fields listed below. It is not a
private licence grant, legal opinion or endorsement by ŠÚ SR. It supersedes
the rights-pending checkpoint for these two projections only.

## Publisher terms and correspondence

Live [official terms](https://slovak.statistics.sk/wps/portal?urile=wcm:path:/obsah-sk/static-content/onas/webova-stranka/podmienky-pouzivania)
and the Slovak rendering linked in the [original review](susr-geography-rights.md)
both show **13.10.2026** as their last update. Relevant excerpts from the
Slovak rendering (line breaks condensed; omitted clauses are not waived):

> Štatistické informácie zverejnené prostredníctvom webových sídiel, verejných databáz a ďalších elektronických služieb prevádzkovaných Štatistickým úradom Slovenskej republiky je možné:
>
> - šíriť (kopírovať, sprostredkovávať a distribuovať verejnosti);
> - využívať a citovať v iných dielach;
> - využívať komerčne.

> ako zdroj informácii bude uvedený Štatistický úrad Slovenskej republiky (nesmie tým však vzniknúť dojem, že Štatistický úrad SR podporuje užívateľov informácii a údajov alebo spôsob, akým dielo užívajú);

> v prípade šírenia informácii Štatistický úrad SR uplatňuje použitie medzinárodnej verejnej licencie Creative Commons Attribution License (cc-by) 4.0 a vzniká povinnosť uviesť podmienky tejto licencie, najlepšie priamym odkazom na internetovú stránku www.statistics.sk;

> pravidlá upravujúce opakované použitie dokumentov Štatistického úradu SR neplatia pre dokumenty, na ktoré sa vzťahujú práva duševného vlastníctva tretích strán;

> používanie robotov, pavúkov (spiders, crawlers) a ďalších podobných automatizovaných nástrojov na zhromažďovanie a sťahovanie údajov spôsobom, ktorý neprimerane zaťažuje informačné systémy úradu, ohrozuje ich stabilitu alebo obmedzuje dostupnosť služieb pre ostatných používateľov, je zakázané.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) permits sharing and
adaptation, including commercial downstream reuse, with attribution, a licence
link and change disclosure, without implying endorsement or imposing additional
restrictions. The terms also disclaim liability and reserve access controls.
Acquisition for OpenSK remains manual. Neither licence nor correspondence
grants permission for automated harvesting.

The November 20 reply identified LSUJ1/0024 and LSUJ2/0025 as the office's
official sources but did not determine the reuse questions. On **November 27,
2026 at 16:25** (maintainer-reported; timezone not supplied), a further ŠÚ SR
reply in the geography correspondence directed the maintainer to the public
portal's Conditions of Use for statistical files. This is relevant evidence of
where the publisher places its reuse conditions, not express approval of
OpenSK or a ruling on each requested use. No new correspondence was sent.

## Why these exact projected fields fall within scope

- The [official export catalogue](https://zber.statistics.sk/metaudaje/ciselniky)
  identifies ŠÚ SR as its operator and describes its files as statistical
  codelists for statistical outputs. This is an electronic service operated by
  the publisher covered by the quoted scope, not a PortalVS or MetaIS export or
  an outbound link to an external distributor. The earlier direct reply names
  these two classifiers and this catalogue; the maintainer confirmed the exact
  files downloaded there on 2026-11-27. The reviewed CSV hashes and schemas are
  in the [acquisition manifest](susr-geography-acquisition.json). Local browser
  download metadata corroborates the `zber.statistics.sk` origin but does not
  retain a file-specific URL; the catalogue link is the reproducible entry point.
- The catalogue explains that standardized codelists may be harmonized with
  public-administration standards. The earlier classifier metadata review
  identified ŠÚ SR as main gestor for both and found no classifier-specific
  reuse exception. Harmonization, administrative responsibility and the use of
  standard territorial facts are not a copyright notice or evidence of a third
  party owning this export. The catalogue HTML check did not expose per-row
  export metadata; no separate row-level licence badge is claimed.
- Neither exact CSV contains a licence or third-party rights notice. Review
  covers the specific projection, not all other statistical or registry data:
  `code`, `note`, `officialTitle`, with `mediumTitle` used to confirm district
  display and `validFrom`/`validTo` used for selection. No logos, map geometry,
  supplemental `info` or `additionalInfo`, embedded notices, or records from
  other providers are redistributed. Region links are verified against the
  existing Eurostat region namespace, not copied from the Eurostat file. No
  evidence of third-party intellectual-property restriction applies to these
  projected fields in the reviewed captures.
- The independent build reproduces every public record without using PortalVS
  to fill or order values. Only outputs of that build are attributed to ŠÚ SR.
  No retroactive rights upgrade for old PortalVS snapshots, their metadata, or
  the unchanged PSC dataset. Recheck new exports and rights evidence before
  refreshing; a conflicting notice or rights claim reopens the gate.

Attribution: **Štatistický úrad Slovenskej republiky — LSUJ1/0024 and LSUJ2/0025**;
see the official catalogue and CC BY 4.0 links above. OpenSK normalized the CSV
to JSON, projected active domestic records, preserved compatible IDs, derived
parent links and formatted display names. OpenSK is not operated or endorsed
by ŠÚ SR. The repository MIT licence covers code, not the upstream data.
