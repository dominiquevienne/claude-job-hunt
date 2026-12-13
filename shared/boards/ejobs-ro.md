# Board measurement — eJobs (`www.ejobs.ro`, Romania): the first national board — **403 to our client (a Cloudflare block), served to a tab; its rules bound the reading to 10 pages**: 400 adverts read against the 15 874 its title states

<!-- verified: 2026-12-08 -->

<!-- hosts: www.ejobs.ro -->
<!-- script: none -->
<!-- countries: RO -->
<!-- terms-read: forbids-automation · https://www.ejobs.ro/#terms · 2026-12-13 -->
<!-- terms: forbids-automation · § 7.5: robots, bots, spiders, crawlers, text and data mining · 2026-12-13 -->
<!-- content: measured · **a real browser tab, 2026-12-08 16:14:00–16:14:44 UTC: `/locuri-de-munca` and `/locuri-de-munca/pagina2` … `/pagina10`, every page served directly (no interstitial, no widget — bound 0), 40 adverts each: 400 distinct adverts read** — the ten pages the rules allow · 2026-12-08 -->
<!-- witness: the title states «Locuri de Munca • 15874 Joburi» (16:14:00 and 16:14:44 UTC) — printed beside the 400 read; the rules refuse page 11 onward, so the 400 are a sample, never a ratio of coverage · 2026-12-08 -->
<!-- route: browser · 400 · 2026-12-08 -->

**The second of Romania's order of market (after the public service, `anofm-ro.md`),
measured 2026-12-08 16:04–16:14 UTC; issue #1786.** No other issue named the host
(the host ejobs.md is Moldova's, redirected to rabota.md, #1500).

```
rules        /robots.txt                       200, 901 B — `*`: Allow */pagina2$ … */pagina10$; Disallow */pagina,
                                               */sort-publish, /oauth/
our client   /locuri-de-munca                  403 ×2, 4 928 B, «Attention Required! | Cloudflare … you have been
                                               blocked» — the same normalised body twice (16:13:37, 16:13:44): bound 0
a tab        /locuri-de-munca … /pagina10      served, 10 × 40 = 400 distinct adverts, 16:14:00–16:14:44 UTC
```

## The rules bound the reading

Page 11 onward is refused in writing (`Disallow: */pagina` after the ten
`Allow` lines): **the 400 are the most any route may read** of the list as served,
newest first. No total is rebuilt from them.

## Not established

- The fields of a card (title, employer, place, pay) were not extracted — only the
  advert ids were counted. A tab-driven reading would carry them.
- Whether the sitemap enumerates the adverts (not read).

## Refused in writing by the publisher

> «Este interzisă utilizarea de mijloace automate, inclusiv script-uri, aplicații de tip robot, bot, spider, crawler și/sau sau orice aplicații/programe de calculator, ce pot înșela sau simula anumite activități […]»

> «[…] preluarea sistematică de conținut sau date de pe Platformă și extragerea de text și date (cum ar fi utilizarea oricăror tehnici de analiză automată […], inclusiv extragerea de date, indexarea, colectarea de conținut sau căutarea în baze de date) prin roboți/bots sau alte mijloace tehnice, automate sau manuale, […] este interzisă în mod expres fără acordul prealabil scris al Societății.»

<https://www.ejobs.ro/#terms>, read 2026-12-13 in a tab («Termeni și condiții», opened by the footer link); our client gets 403 on the home page.

In English: the use of automated means, including scripts, robot, bot, spider or crawler applications, is forbidden; the systematic taking of content or data from the Platform and text and data mining (data extraction, indexing, content collection) by robots/bots or other technical means is expressly forbidden without prior written consent.

No sum of money is named for it (the only penalty in the terms is 0.1 % a day on late invoices).

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.ejobs-ro.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
