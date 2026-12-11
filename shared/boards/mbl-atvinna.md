# Board measurement — Morgunblaðið, Atvinna (`www.mbl.is`, Iceland): the national newspaper's job section — **the declared client gets a Cloudflare challenge (403 «Just a moment...»), a real browser tab is served WITHOUT A CLICK: 9 adverts on 2026-12-08, each with employer, title and deadline**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.mbl.is -->
<!-- script: none -->
<!-- countries: IS -->
<!-- terms-read: forbids-automation · https://www.mbl.is/mogginn/hofundarrettur/ · 2026-12-10 -->
<!-- content: measured · **a browser tab is served `https://www.mbl.is/atvinna/` («Atvinna») without a click and without any challenge element in the page, 11:07:34–11:07:58 UTC: 9 adverts, each an employer, a title and «Umsóknarfrestur» (the application deadline), linking `/atvinna/<n>/` (10388 to 10401); no pager, no stated count; filters by field, region and working time; a link to the printed weekly supplement as a PDF. The declared client still gets 403 «Just a moment...» on `/atvinna/` and on the rules file, twice each at 11:07:25Z (5 385 to 5 389 B, md5 moving) — a challenge for the client, not for the browser** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.mbl.is/atvinna/` 403 ×2 (5 380 / 5 381 B, md5 moving, `server: cloudflare`), «Just a moment... Enable JavaScript and cookies to continue»; `/robots.txt` 403 (5 383 B) — rules unread, `certain: False`** · 2026-12-07 -->
<!-- witness: none stated — the page states no count; 9 deadlines read against 9 advert links, the same set · 2026-12-08 -->
<!-- route: browser · 9 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->
<!-- terms: forbids-automation · the copyright notice · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the copyright notice:

> «Einstaklingum og fyrirtækjum er óheimilt að: (a) safna, afrita eða dreifa efni sem birt er á mbl.is […] Allt framangreint á við hvort heldur sem það er framkvæmt af einstaklingum, fyrirtækjum eða starfsmönnum fyrirtækja, eða af hálfu hugbúnaðar („bot“) eða vélræns tækis af hverju tagi»

In English: individuals and companies may not (a) collect, copy or distribute material published on mbl.is […]
All of the above applies whether it is done by individuals, companies or their employees, or by software
(«bot») or a mechanical device of any kind.

<https://www.mbl.is/mogginn/hofundarrettur/>, read 2026-12-10.

Scope: the same text lets individuals make electronic copies for private use; it says that a breach may lead
to a claim for payment or damages, and a serious one to a report to the police, and it sets no amount.

The permission, higher in the same text: «Einstaklingum er ennfremur heimilt að gera rafræn eintök af efni birtu á vefsvæðunum ef
notkun efnisins er til einkanota.», that is, individuals may also make electronic copies of what the sites publish when it is for
private use. `[…]` marks words left out of the quotation.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the
user writes `boards.mbl-atvinna.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j),
`checked_run.py tab mbl-atvinna` answers «off»: no tab is opened on it, and the scan report names it as not read, with the
clause. With the line it is read as before, in the user's name. The refusal stands either way (#2315).

## Measured 2026-12-08 — the browser is served the 9 adverts without a click

**Read for #1459, 2026-12-08 11:07:25–11:07:58 UTC.**

```
our declared client  /robots.txt, /atvinna/   403 ×2 each, «Just a moment...»   11:07:25Z
                     5 385 to 5 389 B, md5 moving — a Cloudflare challenge
a real browser       /atvinna/  «Atvinna»   served, no challenge element   11:07:34Z
                     9 adverts: employer, title, «Umsóknarfrestur» (deadline)
                     links /atvinna/<n>/ — 10388 to 10401; no pager
```

- **Bound 1** — `robots.txt` answers 403 to us; since #283 that is an absence
  of rules, `certain: False`. **No `Disallow` was read.**
- **Bound 2** — the challenge stands in front of the CLIENT. **The tab was
  served without a click and without any challenge element in the page**
  (the Unegui case, `unegui.md`). Nothing was solved, clicked or bypassed. A tab
  that ever shows the challenge is recorded as such, and the sweep stops there.

### The recipe a sweep follows

1. Open `https://www.mbl.is/atvinna/` in the user's browser (the guard on that
   exact path first). **If the page shows «Just a moment...» or a checkbox,
   stop: `checked_run.py browser mbl-atvinna --antibot`.**
2. Each advert is a link `/atvinna/<n>/`; read the employer (the line above the
   title), the title and «Umsóknarfrestur: <d>. <month>.» from the list.
3. There is no pager on 2026-12-08: the list is the whole section.
4. **No stated count**: pass the advert links read as `--listed`, and no
   `--witness`.

**Not established**: what an advert page adds (none was opened); whether the
weekly PDF supplement (`/com/cr/atvinna-pdf/…`) carries adverts the web list
does not.

**Found by the Iceland search of #1373 (a country never searched) — the hosts
the country page already named first, then a search — measured 2026-12-07
06:27–06:29 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`, two reads.** The method is written on #1373; no composed
host names. *A measurement, not an adapter.*

```
GET https://www.mbl.is/atvinna/     403 ×2 «Just a moment...»
GET https://www.mbl.is/robots.txt   403
```

A tab next — never a solver.
