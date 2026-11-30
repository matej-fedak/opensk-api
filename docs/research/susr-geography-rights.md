# ŠÚ SR geography rights: general terms versus exact classifiers

> **Historical 0.23.16 checkpoint.** The [0.23.17 production rights review](susr-geography-production-rights.md)
> records the later-disclosed November 27 reply and the applicability decision for the reviewed projections.

## Decision at the checkpoint

- General terms: **`GENERAL_SUSR_TERMS_SUPPORT_CC_BY_4_0`**.
- Exact `0024`/`LSUJ1` and `0025`/`LSUJ2` applicability:
  **`CLASSIFIER_SPECIFIC_APPLICABILITY_PENDING`**.
- Production migration: **`RIGHTS_CONFIRMATION_PENDING`**, independently of
  whether a future technical reconciliation succeeds.

Do not describe these exact files as `SUSR_REUSE_VERIFIED` or
`CC_BY_4_0_VERIFIED_FOR_0024_0025`. The direct reply expressly declined to decide
those questions. These terms do not retroactively license PortalVS-derived
production bytes.

## Live general-terms check — 2026-11-27

Official page: **Podmienky pre využívanie a ďalšie zverejňovanie štatistických
informácii Štatistického úradu SR**.

[Retained official working URL](https://slovak.statistics.sk/wps/portal/ext/aboutus/webpage/terms/!ut/p/z1/jZBBDoIwEEXPwgk60ELrskUpNVUoWMFuDCtCoujCeH4RXRgTkdlN8t7Pn0EO1cj1zb1rm1t36ZvTsB9cdNzrnAnhc8iKNQGVxBzEzmClI1SNgKHqBbBtsQK147kcSB9IiNwcP5Y8JVQDMC1DUDy1xcJgDBzP8-HHcJjnTwBuOr5CbkSmLviX4b5L8meH0sbJpgwiSd7Ax5OXAhTV1DAlcCYCdD1ba2voVOt5D6xwOgY!/dz/d5/L0lDUmlTUSEhL3dHa0FKRnNBLzROV3FpQSEhL3Nr/).

The official long-form URL returned the terms during this check; its displayed
last-update date remains **2026-10-13**. The short `/terms/` address returned
403, so that unsuccessful request alone is not presented as verification.
The catalogue itself was also reachable; its site-wide update date is not the
terms' update date or a classifier-file acquisition date. No classifier CSV/XML
was downloaded during these page checks.

The following is a paraphrase, not a long verbatim reproduction:

| Topic | Current general wording |
| --- | --- |
| Scope | Statistical information published through ŠÚ SR websites, public databases and other electronic services operated by the office. |
| Distribution | Copying, communicating and distributing to the public is permitted subject to conditions. |
| Use | Use/quotation in other works and commercial use are permitted subject to conditions. |
| Attribution | Identify Štatistický úrad SR as source; do not imply endorsement of the user or use. |
| Dissemination licence | CC BY 4.0 is applied to dissemination, with an obligation to state its conditions, preferably by a direct link. |
| Third-party rights | The reuse rules do not cover documents subject to third-party intellectual-property rights. |
| Operational conditions | Liability limitations and possible temporary access restrictions are retained. |
| Automation | Robots, spiders, crawlers and similar automated gathering/downloading tools are prohibited **when used in a manner that excessively burdens the systems, threatens stability or restricts service availability**. Proportionate technical access limits may be applied. |

The load/stability/availability qualification matters. Do not replace it with
the older blanket statement that all automation is prohibited. Conversely it is
not a numeric rate limit, an explicit authorization for this project's automated
classifier acquisition or a waiver of technical restrictions.

## Why the classifier gate remains

The [2026-11-20 reply](susr-geography-clarification.md) is authoritative for source
identity and identifier/hierarchy guidance, but the responding unit explicitly
declined to determine questions 2–6: exact-file CC BY applicability, transformation,
commercial reuse, attribution and automated acquisition. It advised referral to
competent expert departments. General public terms support further inquiry, not
an assertion that the unit answered those questions affirmatively.

The maintainer confirmed a follow-up sent as a reply on **2026-11-27**:
`SENT_AWAITING_REPLY`, day precision. The competent recipient/forwarding has not
been established. No specialist answer or permission is claimed, and the agent
sent no correspondence.

## Acquisition and release gates

This milestone deliberately remains **manual acquisition only** regardless of
the more qualified current general automation wording. The maintainer must use
the [official catalogue](https://zber.statistics.sk/metaudaje/ciselniky) and supply
the exact files and actual acquisition metadata privately. Hashes prove capture
integrity, not permission or a cryptographic publisher signature.

The [completed `SUSR_TECHNICAL_FULL_REPLACEMENT_READY` comparison](susr-geography-reconciliation.md)
establishes technical reproducibility only. Production remains `RIGHTS_CONFIRMATION_PENDING` until
classifier-specific applicability is directly resolved by a competent unit or
equivalent authoritative evidence is established. Then a separate, deliberately
scoped migration can be considered; it is not queued automatically. Technical
failure should instead record the exact blocker and park the migration.

PSC's separate `NO_GO_SUCCESSOR_PSC` gate and the current PortalVS production
provenance are unaffected. The developer pilot can proceed independently without
claims of stable release, unrestricted redistribution or official endorsement.
