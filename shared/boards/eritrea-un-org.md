# Board measurement — United Nations in Eritrea, «Jobs» (`eritrea.un.org`, Eritrea): the allowed page renders its filters and no row; the filter links are refused to everyone (#1821)

<!-- verified: 2026-12-18 -->

<!-- hosts: eritrea.un.org -->
<!-- script: none -->
<!-- countries: ER -->
<!-- terms-read: personal-use · https://www.un.org/en/about-us/terms-of-use · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-18 16:49:13 UTC: `/en/jobs` 200, 42 524 B — the same size as on 2026-12-08 — and still no `views-row` in the view; the filter links stay refused to everyone (#1821); the bundles read on 2026-12-08 19:38–19:39 UTC were not read again** · 2026-12-18 -->
<!-- content: indeterminate · **`/en/jobs` 200 (19:35:30Z, 42 524 B), rules certain and the path allowed: the Drupal view `view-jobs` renders its form and no row, while its own «Closing date» filter lists December 2026, January 2027 and August 2027 — the index holds jobs the page does not render; the filter links (`/en/jobs?f%5B0%5D=closing_date%3A…`) are refused to everyone by `Disallow: /*?f%5B0%5D=*` and were not asked; the page's JavaScript loads no rows, and its filter widget navigates to the refused address — the rows exist only on a path refused to everyone (bound 1)** · 2026-12-08 -->
<!-- witness: the facet `closing_date`'s three options, in the page served to the declared client · 2026-12-08 -->

**The terms**, read on 2026-12-10 at 18:31Z: The United Nations lets a visitor download and copy the materials «for the User’s personal, non-commercial use»; the filter over the 10 890 characters found no word on robots. No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**Found by the coverage order of 2026-12-08** (Eritrea has one adapter, `eritreajobsearch.py`):
a web search names this page among the sources for Asmara. GoAfrica has no job section for
Eritrea (`/er/emploi` answers 404, 19:35:29Z).

```
_robots.allowed('eritrea.un.org', '/en/jobs')                                   open, certain True
_robots.allowed('eritrea.un.org', '/en/jobs?f%5B0%5D=closing_date%3A2026-12')  refused — Disallow: /*?f%5B0%5D=* (User-agent: *)
GET https://eritrea.un.org/en/jobs   200 (19:35:30Z) — 42 524 B, «Jobs | United Nations in Eritrea», 0 row, no pager
```

## Where the rows come from — the page's own JavaScript, read without a tab (19:38–19:39Z)

The page loads two Drupal bundles from its own host (guard open, 200: 8 225 B and 301 260 B).
They hold jQuery, select2 and the Facets widget, and **no call that fetches rows**: no
`views/ajax`, no `fetch(`, no infinite scroll on the view. The Facets behaviour on selection is
`window.location=url`, i.e. a browser **navigates** to the option's address,
`/en/jobs?f%5B0%5D=closing_date%3A…`, the server renders the filtered list there.

**So the only route on which rows exist is the one `Disallow: /*?f%5B0%5D=*` refuses to
everyone.** A `Disallow` read on our path closes every route, the browser included (bound 1);
only an `override_robots` set by the user would open it. Not requested, and nothing else
probed. Whether a bare `/en/jobs` renders rows on other UN country sites was not measured: the
stop here is for Eritrea's page, not a verdict on the template.

**Why it matters beyond Eritrea:** every UN country team runs the same Drupal profile
(`undg_country`) at `<country>.un.org/en/jobs`. A route that opens here opens for many
countries, one instance per country exercised.
