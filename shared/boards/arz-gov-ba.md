# Board measurement — Agencija za rad i zapošljavanje BiH (`arz.gov.ba`, Bosnia and Herzegovina): the State-level Labour and Employment Agency, served (243 KB) at `/bs`, rules open (45 B); the vacancy list is unmeasured; no adapter yet

<!-- verified: 2026-12-08 -->

<!-- hosts: arz.gov.ba, www.arz.gov.ba -->
<!-- script: none -->
<!-- countries: BA -->
<!-- content: measured · **no vacancy list on this host (2026-12-08): its «Oglasi» menu leads to four pages — two bilateral programmes (Slovenia, Germany: agreements, procedure PDFs, a contact person), and «Zapošljavanje u Srbiji» and «Konkursi u Agenciji» served EMPTY; the vacancies are the entities' services' (#1508, #1509)** · 2026-12-08 -->
<!-- witness: none — no count stated · 2026-12-07 -->
**Found by the Bosnia and Herzegovina search of #1365 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:12–07:14 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1365; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('arz.gov.ba', '/bs')   open, certain
GET http://arz.gov.ba/                 200 ×2 via https://arz.gov.ba/bs
```

The State agency coordinates; the vacancies are mostly published by the two
entities' services (`fzzz.md`, `zzzrs.md`) — the list here is the next measure.

## Remeasured 2026-12-08 — the State agency hosts no vacancy list

#1507 left «the list, to measure». Measured by following the site's own menu,
one read per path, `bin/fetch-body.py`, declared client; rules re-read first
(45 B: `*` open, `/cgi-bin/` refused).

    /bs                                              08:11:13Z   200   242 666 B   menu «Oglasi»
    /bs/meni/menu_cmnclncj400uxk03uy00mieba          08:11:27Z   200   111 208 B   four links
    /bs/zaposljavanje-u-sloveniji                    08:11:35Z   200   116 608 B   programme page
    /bs/zaposljavanje-u-njemackoj                    08:11:35Z   200   117 021 B   programme page
    /bs/zaposljavanje-u-srbiji                       08:11:36Z   200   110 442 B   EMPTY
    /bs/konkursi-u-agenciji-za-rad-i-zaposljavanje   08:11:37Z   200   111 232 B   EMPTY

**«Oglasi» is the only notices menu, and it lists no vacancy.** Slovenia and
Germany are pages about the bilateral employment agreements (the Council of
Ministers' PDFs, a nursing-care programme's application forms for Germany, and
a named contact person, not carried here); Serbia and the agency's own
competitions are served with a title and nothing under it. The home page's
other «oglas» is a public notice selling an official vehicle.

**So there is nothing for an adapter to read here, and none is built.** The
country's vacancies are published by the two entities' services, Federalni
zavod (#1508, `fzzz.md`) and Zavod RS (#1509, `zzzrs.md`). Nothing is declared
closed: the host answers, and it is simply not a board.

