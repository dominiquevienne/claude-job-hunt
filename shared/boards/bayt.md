# Assessed — Bayt.com: the rules permit, Cloudflare refuses, the browser reads

<!-- verified: 2026-12-10 -->
<!-- hosts: www.bayt.com -->
<!-- countries: AE SA EG JO LB KW QA BH OM MA DZ LY IQ IN EH -->
<!-- terms-read: forbids-automation · https://www.bayt.com/en/pages/terms/ · 2026-12-11 -->
<!-- content: measured · **three instances exercised in a real tab on 2026-12-10, no challenge shown: Iraq «465 jobs found», 30 cards, pager to 16 (07:31:42 UTC); India «38.8K jobs found», 30 cards, pager to 333 (07:31:45 UTC); Laâyoune «1 jobs found», 1 card (07:26:59 UTC)** — first pages only, the walks not made · 2026-12-10 -->
<!-- content: measured · **Libya, exercised 2026-12-08 14:56:10 UTC in a real browser tab: `/en/libya/jobs/` served directly (200, no redirect, no interstitial, no widget — bound 0), «Jobs in Libya (Dec 2026)», «120 jobs found», 30 `/en/libya/jobs/<slug>-<id>/` cards on page 1 and a pager to page 4 (4 × 30 = 120, consistent)** — one page read, the walk not made · 2026-12-08 -->
<!-- content: measured · **the UAE listing states three figures and the card names them**: «13.6K jobs found» in the listing header, «8378 jobs openings» in its prose, and a pager to 333 pages of 30 (≤ 9 990) — read from a connected browser tab at 12:51 UTC, 30 `/en/uae/jobs/<slug>-<id>/` cards and a JSON-LD ItemList on the page; the declared client gets a 403 of 5 695 B whose md5 moves between two reads (a challenge page, family 3), which the tab passed with nothing to click · 2026-09-13 -->
<!-- witness: three figures the site states about one listing, none equal to another — the header's 13.6K, the prose's 8 378, the pager's 333 × 30; the card carries all three rather than choosing · 2026-09-13 -->
<!-- route: browser · 13600 · 2026-09-13 -->
<!-- counts: AE 13600 (2026-09-13) · IQ 465 · IN 38800 · EH 1 · 2026-12-10 -->
<!-- terms: forbids-automation · § 6.5.10 · 2026-12-11 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 6.5.10:

> «Using or attempting to use any engine, software, tool, agent or other device or mechanism (including without limitation browsers, spiders, robots, avatars or intelligent agents) to navigate or search the Website»

<https://www.bayt.com/en/pages/terms/>, read 2026-12-11 in a tab.

Scope: one text for the whole site, so every country and every address of this card is off; it excepts only the search tools the site itself offers, and § 7.6.2 says scraping and automated harvesting are watched for.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.bayt.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab bayt`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

**DZ added 2026-09-20 (#770):** `https://www.bayt.com/en/algeria/jobs/` read in a connected tab at 12:3x UTC (the clock read 12:31 after the tab) — served without a challenge, its own heading «311 jobs found» for Algeria. The client's route is unchanged (a Cloudflare challenge, 2026-09-13); the browser route now counts Algeria among the countries the board publishes for.

The largest job site in the Middle East and North Africa. **No adapter, and
the reason is a layer, not a policy.**

## Three answers, from three different layers

**`robots.txt` permits the country paths and refuses the generic search.**
Checked per path, which is the only way to see it:

```
True   /en/saudi-arabia/jobs/            (country listing)
True   /en/saudi-arabia/jobs/?page=2     (its pagination)
True   /en/uae/jobs/
False  /en/jobs/?page=2                  Disallow: /en/jobs/?
False  /en/jobs/engineering-jobs/        Disallow: /en/jobs/*-jobs/
```

The refusals are the **generic** search and the category landings, in all
three languages; the country listings are open. A host-level check says
`sweep: True` and tells you nothing about either.

**Cloudflare refuses every scripted request.** 403 with a 5 507-byte
*"Attention Required!"* interstitial on `/`, on `/en/jobs/`, on
`/en/uae/jobs/`, and on `/sitemap.xml` — with ordinary browser headers.
`robots.txt` itself is served normally, which is how the two layers are told
apart: **the rules are readable and the site is not.**

**The browser reads it in full.** `/en/saudi-arabia/jobs/` renders 30
advertisements with title, employer, city, salary band, seniority, experience
and posting age. **So this is a bot wall, not a refusal** — and the two must
not be recorded as the same thing. `shared/robots-policy.md` is the file that
governs consent; this is not a consent question.

## Three different totals on one page, and they do not agree

Read 2026-09-03 on `/en/saudi-arabia/jobs/`:

| where on the page | Saudi Arabia | Riyadh | Jeddah | Qatif |
|---|---|---|---|---|
| header | **5.8K jobs found** | | | |
| SEO prose, foot of page | **6 876** | 1 703 | 345 | 210 |
| sidebar facet counts | | **1 664** | **332** | **153** |

**Every pair disagrees.** The header and the prose differ by about a thousand;
the prose and the facets differ city by city, by 39, 13 and 57. The date facet
adds a fourth: *Past 30 days (2 857)* against a total of 5 800.

**Whichever number a person quotes, the page contains at least two that
contradict it.** This is the shape this repository keeps meeting — *a board's
reported total is not a count* — with the unusual courtesy of publishing the
contradiction in one view. **Anyone writing an adapter here must count rows.**

## Why there is no adapter

Not consent, and not shape. **The site is unreachable from a script and
readable in the browser**, so any read happens in the user's own session — the
same conclusion `shared/robots-policy.md` records for other walled hosts.
There is no scripted route to build on, and building one that pretends
otherwise would produce a Cloudflare interstitial parsed as a board.

**The check that separates the layers is one request**: fetch `robots.txt`
and one page. If the first is served and the second is a 5 507-byte
interstitial, the wall is Cloudflare's and the rules have said nothing.


## 2026-09-13 — the browser route, MEASURED (#222): three figures on one listing, and a challenge the tab passed without a click

```
declared client   GET /en/uae/jobs/     403, 5 695 B, cloudflare — twice, md5 f966d2… then a2f1cd…: a MOVING body, family (3) of robots-policy.md (a challenge page)
tab               /en/uae/jobs/         200 «Jobs in UAE (Sep 2026) - Bayt.com» — no visible challenge, no click asked
                  header «13.6K jobs found» · prose «Bayt.com currently has 8378 jobs openings … 3966 jobs in Dubai, 1661 jobs in Abu Dhabi, 185 jobs in Al Ain»
                  30 /en/uae/jobs/<slug>-<id>/ cards · JSON-LD ItemList · pager ?page=2 … 333  (333 × 30 = 9 990)
```

**The tab was served; the client meets a challenge page that the tab
cleared by itself** — «a passive interstitial is re-read; a challenge
that asks for a click is a stop» (`robots-policy.md`), and nothing asked
for a click. **Three counts on one page**: 13.6K in the header, 8 378 in
the prose, ≤ 9 990 by the pager — the adapter prints the header's figure
as the site's and the other two beside it, never one corrected into
another. The procedure: guard → tab → read the header → `?page=1 … 333`
1.5 s apart collecting `/en/uae/jobs/<slug>-<id>/` → «n emitted, site
states 13.6K (header) / 8 378 (prose)» → close. *One page read.*

## 2026-12-08 — Libya exercised (the countries at zero)

**For the pilot's list of the countries at zero (Libya had no covered board), one
tab under the pilot's rule, the guard on the exact path first (open, certain).**

```
a real tab   https://www.bayt.com/en/libya/jobs/   200, navigate, 0 redirect — «Jobs in Libya (Dec 2026) - Bayt.com»
                                                   «120 jobs found»; 30 cards on page 1; pager to page 4
```

- **Bound 0**: served with no click, no interstitial and no widget.
- **The figure is the site's own**, «120 jobs found»; the pager agrees (4 pages
  of 30). Only page 1 was read; the same procedure as the UAE listing walks
  `?page=1 … 4`.
- `LY` is added to `countries:` because this instance was exercised; the route
  line stays the UAE's figure, the one walked first.

## 2026-12-08 — Laâyoune: the Morocco listing's own place filter, tried both ways (Western Sahara)

**For the pilot's list of the countries at zero (ESH: no card), one tab, the
guard on the exact path first (open, certain).** The Morocco listing links its
own city pages; one of them is Laâyoune. Dakhla is not among them.

```
a real tab   /en/morocco/jobs/                    200 — «Jobs in Morocco», «3K jobs found»; links jobs-in-laayoune/
             /en/morocco/jobs/jobs-in-laayoune/   200 — «Jobs in Laayoune», «1 jobs found»; 1 card, «Laayoune, Morocco»
             /en/morocco/jobs/jobs-in-agadir/     200 — «Jobs in Agadir», «11 jobs found»; 11 cards, all «Agadir»
                                                  14:59:03–14:59:27 UTC, no interstitial, no widget
```

- **The filter reduces** (3K → 1) **and keeps only its place** (the one card is
  in Laâyoune); **a neighbouring city's page carries none of it** (Agadir: 11 of
  11 in Agadir). It is the site's own filter on an address it links; no address
  was composed.
- **What this establishes**: a Moroccan board lists Laâyoune, by place, with 1
  advert on 2026-12-08. Dakhla has no city page.
- **Decided by the owner, 2026-12-10 (Q31, «31: oui»): `EH` is in `countries:`.** Bayt files these
  adverts under «Morocco» and writes «Laayoune, Morocco»; they count for Western Sahara **and stay
  counted for Morocco**. The decision covers Bayt's Laâyoune place filter only. Another board follows
  the same rule only if the board itself writes the place.
- **Re-read in a tab on 2026-12-10 at 07:26:59 UTC:** «1 jobs found», 1 card. A count of 0 one day would
  be the state of the list, and `EH` would stay.

## 2026-12-10 — Iraq and India, in a real tab

```
a real tab   /en/iraq/jobs/    «Jobs in Iraq (Dec 2026)», «465 jobs found», 30 cards, pager to 16    07:31:42 UTC
             /en/india/jobs/   «Jobs in India (Dec 2026)», «38.8K jobs found», 30 cards, pager to 333 07:31:45 UTC
```

Our client was challenged on both lists on 2026-12-09 (Cloudflare, 403). The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
**India's pager ends at 333 pages of 30, about 9 990 adverts**, far under the 38.8K stated: the same ceiling as
the UAE's. Walk a narrower list, or say what was not reached.
