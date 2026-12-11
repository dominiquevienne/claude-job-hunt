# Board adapter — Poslovi.ba (`www.poslovi.ba`, Bosnia and Herzegovina): «Online berza poslova» — shipped as `posloviba.py`, the one POST its own list page makes, read against the 22 it states (2026-12-07)

<!-- verified: 2026-12-07 -->

<!-- hosts: www.poslovi.ba, poslovi.ba -->
<!-- script: posloviba.py -->
<!-- countries: BA -->
<!-- terms-read: no-clause · https://www.poslovi.ba/uslovi-i-pravila-koriscenja · 2026-12-10 -->
<!-- content: measured · **`posloviba.py jobs` read 22 of the 22 the list states («Pronađeno je 22 rezultata pretrage»), one POST, 2026-12-07 23:35Z.** Earlier the same day: **`/` 200 ×2 (82 601 B, md5 8a18f706b534 identical), Apache, «Poslovi.ba - Online berza poslova»; adverts on the front carry the employer and a closing date («Poslovođa (m/ž), Fructa Trade d.o.o Banja Luka, Rok: 17.12.2026»). Rules 132 B, `*` open. No count stated** · 2026-12-07 -->
<!-- witness: stated — `/jobs/jobs_ajax/0` states «Pronađeno je 22 rezultata pretrage» and carries 22 distinct rows · 2026-12-07 -->
**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.poslovi.ba', '/')   open, certain
GET https://www.poslovi.ba/              200 ×2
```

## Shipped 2026-12-07 — `posloviba.py` (#1513)

**The route.** `/jobs` is a shell: its own script posts the search form `#form_jobs` to `/jobs/jobs_ajax/<page>` and drops the answer into `#jobs_ajax`. With the form's defaults (`is_list=1`, empty keywords, `filter_sort=1`, `filter_start=0`, `filter_stop=0`, no checkbox — the «all» boxes carry no name), page 0 answered «Pronađeno je **22** rezultata pretrage» and the 22 rows, with no pager. The path is allowed (`*` refuses six technical directories only, no `Crawl-delay`; one request a run, 2 s ours).

**Each row**: the title, the employer by name, the place and the deadline («Rok: 04.01.2027»). Nothing beyond the row is read, so no contact can be carried. A count larger than the rows read makes the run PARTIAL (exit 6), never a smaller board.

