# Board adapter — GoAfrica, emploi Niger (`www.goafricaonline.com` `/ne/emploi`, Niger): the directory's Niger job section — **«776 résultats» counts every advert ever posted, and the newest was posted on 12 May 2026 and has closed**; adapter `goafrica.py --country ne`, which emits only open adverts and says «0 open today» otherwise

<!-- verified: 2026-12-08 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: NE -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1572): `goafrica.py jobs --country ne` at 12:43:28Z — «0 open today»: the list (newest first) states 776 résultats over every date; 10 advert pages read, 10 expired (`validThrough` before today), the walk stopping after 10 in a row; the first advert of the list was posted 2026-05-12. Measured the same day 12:38–12:46Z: page 1 ids 19036–20149 posted 23 Apr.–12 May 2026, page 2 April 2026, page 26 Feb.–Mar. 2025; `job-20149` posted 2026-05-12, `validThrough` 2026-05-18** · 2026-12-08 -->
<!-- content-2026-12-07: measured · **`https://www.goafricaonline.com/ne/emploi` 200 ×2 (443 379 B, the body varies), Cloudflare, «Offres d'emploi, recrutement à Niamey et au Niger»; «776 résultats», a pager to 26; 30 distinct `/ne/emploi/job-<id>-<slug>` links; employers listed with their counts («ANPE Emploi 54 offres d'emploi»). Rules open for this path. The Gabon instance is card goafricaonline.md** · 2026-12-07 -->
<!-- witness: the list's own «776 résultats» (every date) against the adverts read: 10 read, 10 expired, 0 open · 2026-12-08 -->
<!-- witness-2026-12-07: the page's own «776 résultats» · 2026-12-07 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline-ne.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**Found by the Niger search of #1382 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
08:42–08:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1382; no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.goafricaonline.com', '/ne/emploi')   open, certain
GET https://www.goafricaonline.com/ne/emploi              200 ×2 — «776 résultats»
```

The count spans every date: a search result found offers closed in 2025, so
the live share is the next measure.

## Décision du propriétaire, 08.12 (Q14) — l'adaptateur est construit

**Décision du propriétaire, 08.12 (Q14) : « 14 oui » (verbatim relayé par le pilote) — l'exclusion GoAfrica est levée pour les sections emploi ; règle du pilote du 08.12 : seules les annonces encore ouvertes sont émises, et zéro ouverte est un état, pas une panne.**

`goafrica.py jobs --country ne` reads the list newest first and each advert's own `JobPosting`.
It emits an advert only while its `validThrough` is today or later; an advert with no deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. **It does not stop at the first expired advert**, because the list is
ordered by posting date and not by deadline (`job-20149`, newer, closed on 18 May; `job-20146`,
older, on 23 May): it stopped (until 2026-12-09, see below) after 10 expired adverts in a row, a declared bound. On 2026-12-08 the
section had nothing open, and the run says so and exits 0, as `kariyerkktc.py` does.

## The walk's stop rule changed, 2026-12-09 (#1957)

Until 2026-12-09 the walk stopped after 10 expired adverts in a row. Two full walks the same
day showed that rule losing open adverts behind runs of expired ones (Guinea: 76 open, the old
rule stopped at 14). **The walk now stops at the first list card whose «Posté le» is more than
180 days old** (`--days N` widens it). Remeasured under it, `goafrica.py jobs --country ne`,
17:06:50–17:06:52Z, exit 0: 0 open today — no advert page read: the newest card, job-20085, was posted 2026-05-12, before the window. A zero is the section's state, not a failure. The list states 776 résultats (every date); 1 list page(s), 0 advert page(s) read: 0 expired, 0 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-20085, 2026-05-12), a window of 180 days.
