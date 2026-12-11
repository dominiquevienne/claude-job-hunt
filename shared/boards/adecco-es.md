# Board adapter — Adecco Spain (`www.adecco.com/es-es`): the fifth country file of the platform `adecco.py` already reads — shipped as `adecco.py --host es`, one `BOARDS` entry and a Spanish telephone branch

<!-- verified: 2026-12-07 -->

<!-- hosts: www.adecco.com -->
<!-- script: adecco.py -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.adecco.com/es-es/condiciones-de-uso · 2026-12-11 -->
<!-- route: http -->
<!-- content: measured · `sitemap-jobs-spain-es.xml`, DECLARED in `jobsindex.xml` beside `sitemap-jobs-unitedstates-es.xml`, answers 200 with 824 849 B and 3 858 `<loc>`, all distinct, all under `/es-es/ofertas-trabajo/<slug>/<id>`; `adecco.py search --host es --all --limit 3` run against the live host at 23:12Z read 5 adverts, kept 3, and 2 answered 410 Gone · 2026-12-07 -->
<!-- witness: none — the board states no total; 3 858 is our count of distinct `<loc>` in the file it publishes · 2026-12-07 -->

**The route, as the `route:` line stated it** (moved out of the line word for word, #2062 — the line now reads `http` alone, which the country pages can read):

OPEN — `allowed()` on the sitemap and on an advert path of `www.adecco.com`: `allowed: True`, `certain: True`, `crawl_delay: None`, so no Crawl-delay is written and the pace is the adapter's own (`--delay`); `www.adecco.es/robots.txt` serves the HOME PAGE (305 111 o, the md5 of `/`, 2026-10-05, `agencias-es.md`), which is why the rules that bind are `www.adecco.com`'s, where the sitemap and the adverts live · 2026-12-07

## Shipped 2026-12-07 — one `BOARDS` entry (#1025)

**The country file was READ, not guessed.** `jobsindex.xml` (5 042 B) names `sitemap-jobs-spain-es.xml`; it also names `sitemap-jobs-unitedstates-es.xml`, so `es` is the COUNTRY, never the Spanish-language US front.

**What the adverts carry.** The same JobPosting as the other fronts: `adecco` as `hiringOrganization` on every advert (an agency board — the client is never named), a region on every advert. **The currency field holds `EUR `** here, where the French front writes the country «France » into it: the key `currency_field_holds_a_country` keeps its name for every front, and on this one it holds a currency. Salaries were real on 5 of 11 adverts read that evening (hourly 9–11 EUR, monthly 1 409, yearly 23 772 and 28 000) and `0`/`null` on the rest.

**The redaction needed a branch, and it runs on this front alone.** None of the Spanish forms — `612 345 678`, `+34 612 345 678`, `91 123 45 67`, `612345678` — was caught by the shared `PHONE_RE` (measured). `ES_PHONE_RE` takes nine digits opening on 6–9, `+34`/`0034` optional, spaces or dashes; the FR/NO/FI/IT fronts and their measured money samples are untouched. **Declared limit: a DOTTED number (`91.123.45.67`) is not withheld** — the dot is the Spanish thousands separator, and `900.000.000` must survive. 0 contact on the 11 Spanish adverts read.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header, which the country's home page links: the paragraphs that forbid or
limit something, not every line.

> «No debe obtener ni intentar obtener el contenido por medio de procedimientos que no sean los que el sitio web pone a su disposición.»

In English: you may not obtain the content, or try to, by procedures other than those the site makes available to you.
The next sentences forbid reproducing, extracting or reusing any part of the site. No robot is named. **The reading
applied**, the same as on `adecco.md`: public pages and the sitemap that `robots.txt` declares are means the site offers, and a
person reads them for their own search. **It can be disputed.**
