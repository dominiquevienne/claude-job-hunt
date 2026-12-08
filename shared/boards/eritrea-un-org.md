# Board measurement — United Nations in Eritrea, «Jobs» (`eritrea.un.org`, Eritrea): the allowed page renders its filters and no row; the filter links are refused to everyone (#1821)

<!-- verified: 2026-12-08 -->

<!-- hosts: eritrea.un.org -->
<!-- script: none -->
<!-- countries: ER -->
<!-- content: indeterminate · **`/en/jobs` 200 (19:35:30Z, 42 524 B), rules certain and the path allowed: the Drupal view `view-jobs` renders its form and no row, while its own «Closing date» filter lists December 2026, January 2027 and August 2027 — the index holds jobs the page does not render; the filter links (`/en/jobs?f%5B0%5D=closing_date%3A…`) are refused to everyone by `Disallow: /*?f%5B0%5D=*` and were not asked** · 2026-12-08 -->
<!-- witness: the facet `closing_date`'s three options, in the page served to the declared client · 2026-12-08 -->

**Found by the coverage order of 2026-12-08** (Eritrea has one adapter, `eritreajobsearch.py`):
a web search names this page among the sources for Asmara. GoAfrica has no job section for
Eritrea (`/er/emploi` answers 404, 19:35:29Z).

```
_robots.allowed('eritrea.un.org', '/en/jobs')                                   open, certain True
_robots.allowed('eritrea.un.org', '/en/jobs?f%5B0%5D=closing_date%3A2026-12')  refused — Disallow: /*?f%5B0%5D=* (User-agent: *)
GET https://eritrea.un.org/en/jobs   200 (19:35:30Z) — 42 524 B, «Jobs | United Nations in Eritrea», 0 row, no pager
```

**What this is:** a list whose rows a browser gets from elsewhere, and the only links the
page itself gives to narrow it are refused to everyone. Nothing else was asked: an
indeterminate is not probed, and the address the rows come from is to be read and confronted
with the rules before any tab is opened.

**Why it matters beyond Eritrea:** every UN country team runs the same Drupal profile
(`undg_country`) at `<country>.un.org/en/jobs`. A route that opens here opens for many
countries, one instance per country exercised.
