# Board adapter — goafricaonline.com (Gabon): a business directory, **with a jobs section `/ga/emploi` that its sitemap does not list** — «24 résultats» on 2026-12-08, none open; adapter `goafrica.py --country ga`

<!-- verified: 2026-12-08 -->

<!-- hosts: goafricaonline.com, www.goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: GA -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1572): `/ga/emploi` (200) states «24 résultats»; `goafrica.py jobs --country ga` at 12:43:58Z — «0 open today»: 15 advert pages read, 10 expired (`validThrough` before today), 5 declaring no deadline (not emitted; `job-21039`, the first of the list, posted 2026-07-14, states none on its page either), the walk stopping after 10 expired in a row** · 2026-12-08 -->
<!-- route-2026-10-27-lifted: none · non faisable — « sort du faisable », décision du propriétaire du 26.10.2026, par OBJET et non par classe (§2 sexies) — measured 2026-10-27: unlike the two hosts closed by the SAME decision, this name RESOLVES (NOERROR on both 1.1.1.1 and 8.8.8.8, apex AND `www.`), its `robots.txt` reads 200 with no `Disallow` on our path, and the sitemap index it declares enumerates 739 `<loc>` over 137 countries under EXACTLY FIVE file names — `companies.xml` 321, `categories.xml` 138, `pages.xml` 138, `shoppings.xml` 137, `cms.xml` 5 — and not one of them is a job file; Gabon's five are categories, shoppings, pages and companies ×2. A business directory, not a board · 2026-10-27 -->
<!-- witness: 2 HTTP requests, both 200, as Claude-User — `https://www.goafricaonline.com/robots.txt` 343 o md5 a2266f99d536 at 06:10:20Z, and `https://goafricaonline.com/sitemap.xml` 90 678 o md5 e25e36e9fc2c at 06:10:44Z; the sitemap lives on the APEX and the rules on `www.`, so the guard was taken twice, on each exact host · 2026-10-27 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

## Correction, 2026-12-08 (#1572): the exclusion is lifted for the jobs section

**Décision du propriétaire, 08.12 (Q14) : « 14 oui » (verbatim relayé par le pilote) — l'exclusion GoAfrica est levée pour les sections emploi ; règle du pilote du 08.12 : seules les annonces encore ouvertes sont émises, et zéro ouverte est un état, pas une panne.**

The measurement below concluded «a business directory, not a job board» from the sitemap index:
its five file names hold no job file. That is still true of the SITEMAP, and it was not true of
the SITE: `/ga/emploi` is a jobs section that the sitemap does not list («24 résultats» on
2026-12-07 and 2026-12-08). The `route: none` line of 2026-10-27 is kept as dated history
(`route-2026-10-27-lifted`), no longer as the card's route. `goafrica.py jobs --country ga` reads
the section; on 2026-12-08 nothing in it was open, and the run says so and exits 0. *What follows
is the measurement of 2026-10-27, unchanged.*

**This card closes a host that answers.** *Its two companions under the same
owner decision — `bestjobs.mg` and `emploimali.com` — are NXDOMAIN, so nothing
could be asked of them. Here everything could be asked, it was, and the answer
is that this is not a job board.*

## Step 1 — the rules were READ, and they do not refuse us (2026-10-27 06:10:20 UTC)

```
www.goafricaonline.com/robots.txt   HTTP 200, 343 o   state: read, certain: True
user-agent: *   disallow: /api/*  /graphql*  /ajax/*  /event-stats/*  /switch_to_mobile*
Sitemap: https://goafricaonline.com/sitemap.xml      <- the APEX, not the `www.` host
```

**Nothing in those rules touches a listing path**, so this card is not a
refusal of any kind: neither borne 1 (`Disallow` on our path), nor borne 0
(a transport refusal), nor a challenge. *And the declared sitemap lives on a
DIFFERENT host from the rules that declare it, so the guard was taken again on
the apex — `robots.txt` binds a HOST, not a brand.*

**And there is no `Crawl-delay` anywhere in those 343 bytes, which is a fact
about US and not about the host.** *A file that writes its delay tells us how
to respect it; a silent file does not tell us there is none — and the only way
to learn where an unwritten threshold sits is to cross it, so we do not learn
it.* **The cadence here would therefore be ours to set, and nothing was
marched: two requests, forty-four seconds apart, and no listing was walked.**

## Step 2 — the sitemap index enumerates what the site is, and it is not employment

```
739 <loc>, raw count and extracted count AGREE (so no CDATA, nothing dropped)
137 countries, and FIVE file names cover all 739 :
     321  companies.xml      138  categories.xml      138  pages.xml
     137  shoppings.xml        5  cms.xml
Gabon (/ga/) : categories · shoppings · pages · companies?page=1 · companies?page=2
```

**This is an ENUMERATION and not a search for an absence, and the difference is
the whole measurement.** *Asking «&nbsp;does it say `job`, `emploi`,
`recrutement`&nbsp;?&nbsp;» returns zero for six retyped patterns, and a zero
obtained that way cannot tell «&nbsp;there is none&nbsp;» from «&nbsp;I asked
badly&nbsp;».* **Listing every file name the index carries answers without
asking anything: five names, all of them businesses, categories, pages, shops
and CMS content.** *A first attempt to classify them returned `(index)` for all
739 — the pattern captured nothing — and it is not published here.*

## What this card does not say

**It does not say the operator declared anything.** *The third form of refusal
validated in class on 06.10.2026 is «&nbsp;an operator who declares its own
platform closed or unavailable&nbsp;», and this operator declares nothing: the
platform is alive and serving. What closes this host is the owner's decision of
26.10.2026 on this OBJECT, and the measurement above is its reason, not its
authority.*

**And it does not say anything about the 136 other countries the index
declares.** *`countries:` carries GA alone, because GA is what was asked and
what the Gabon page names; the index covering 137 countries is recorded here
and claimed nowhere.* **A card that claimed 137 would add this host to 137
denominators on the strength of one page's question.**

## The walk's stop rule changed, 2026-12-09 (#1957)

Until 2026-12-09 the walk stopped after 10 expired adverts in a row. Two full walks the same
day showed that rule losing open adverts behind runs of expired ones (Guinea: 76 open, the old
rule stopped at 14). **The walk now stops at the first list card whose «Posté le» is more than
180 days old** (`--days N` widens it). Remeasured under it, `goafrica.py jobs --country ga`,
17:06:52–17:07:04Z, exit 0: 0 open today — the first advert of the list (newest first), job-21039, posted 2026-07-14, closing None. A zero is the section's state, not a failure. The list states 24 résultats (every date); 1 list page(s), 5 advert page(s) read: 0 expired, 5 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-17919, 2026-03-18), a window of 180 days.

## Adverts without a deadline are emitted up to 60 days, 2026-12-10 (#2051)

Until 2026-12-10 an advert that writes no deadline was never emitted. It now is, when posted at most
60 days ago (`--max-age N`), with `closes: null`. **Over the eleven sections shipped before that day,
this adds 38 adverts: 132 emitted instead of 94.** One run per section, 2026-12-10 07:48:44–08:11:48Z, each exit 0:

| Section | Open, emitted | Of which without a deadline (new) |
| :-- | --: | --: |
| Benin (`bj`) | 41 | **35** |
| Togo (`tg`) | 4 | 2 |
| Guinea (`gn`) | 77 | 1 |
| Mali (`ml`) | 5 | 0 |
| Burkina Faso (`bf`) | 3 | 0 |
| Cameroon (`cm`) | 2 | 0 |
| Niger, Gabon, Congo, Djibouti, Burundi | 0 | 0 |

**Whether those 38 are still open is not established:** the advert gives no date, and 60 days is our limit, not
the site's. Senegal was shipped under this rule and is on its own card.

## Haiti: read once, not declared (#2836, 2026-12-23)

- **Where the address came from:** a web search during the pilote's coverage pass on Haiti returned `/ht/emploi`.
- **The lift:** the pilote lifted the host's pause line for one Q56 reading. The only tool allowed was `bin/fetch-body.py`,
  with **no run of `goafrica.py`**. The line was put back afterwards.
- **`robots.txt`** (16:56:02Z, 200, 3 019 B): Claude-User is allowed under `*`. ClaudeBot is refused by name, which does
  not bind Claude-User.
- **The list** (`/ht/emploi`, 16:56:12Z, 200, 143 283 B) states «2 résultats».
- **What the parser reads:** the adapter's own `stated`, `cards` and `card_dates`, run on that saved page, read 2 cards.
  Both are «RECRUTEMENT OIIPC CANADA», an organisation that helps people emigrate to Canada, recruiting its own staff:
  job-23117 (Saint-Marc, posted 2026-10-22) and job-19512 (Port-au-Prince, posted 2026-05-04).
- **What is unknown:** no advert page was read, so the deadlines are unknown. Both cards are past the 60-day `MAX_AGE`.

**Haiti is not declared, and no `ht` instance is written** (the pilote, 2026-12-23, after #404). Nothing was run, and
the two cards are probably stale.
- **Why no instance either:** each GoAfrica instance carries its own card, which holds the user's `terms_acknowledged`
  answer. A card that names `goafrica.py` must declare its country, so an instance cannot exist undeclared.

**DÛ:** when a later Q56 reading runs `goafrica.py` on `ht` and reads a current advert, add `"ht": "HT"` to
`COUNTRIES` together with a Haiti card of its own (`countries: HT`), as for the other thirteen sections.
