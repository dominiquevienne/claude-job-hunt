# Board adapter — Praca.by (`praca.by`, Belarus), a general job board outside the HeadHunter network: **`pracaby.py` reads the newest vacancy cards its own sitemap lists, each from its JobPosting** — off by default, its terms forbid scripts and robots

<!-- verified: 2026-12-23 -->

<!-- hosts: praca.by -->
<!-- script: pracaby.py -->
<!-- countries: BY -->
<!-- terms-read: forbids-automation · https://praca.by/info/soglasheniye-ob-ispolzovanii-portala/ · 2026-12-10 -->
<!-- terms: forbids-automation · § 7.7 · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `sitemap-card-vacancies.xml.gz` (15:45:03Z, 51 577 B packed) lists 9 634 vacancy cards `/vacancy/<id>/`, lastmod from 2025-12-23 to 2026-12-23, 1 004 on that day; one card page (`/vacancy/749053/`, 15:45:26Z) carries a whole JobPosting, which `pracaby.py`'s parser reads offline · 2026-12-23 -->
<!-- witness: the sitemap file's own count of vacancy cards — 9 634 · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #1783)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»), which replaced the decision of 2026-12-10 that had left it unbuilt.

## Refused in writing by the publisher

The «Соглашение об использовании портала», § 7.7:

> «Не допускается использование программных средств (скриптов, роботов) для считывания или сбора информации (данных) из Системы.»

In English: the use of software (scripts, robots) to read or collect information (data) from the System is not allowed.

<https://praca.by/info/soglasheniye-ob-ispolzovanii-portala/>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: the user agreement says the same at § 5.1.11

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.praca-by.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `pracaby.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## The route (2026-12-23)

- **Rules** (15:44:48Z, 2 777 B): `*` refuses `/search/vacancies`, `/region/vacancies`, `/*?$`, `/resume/` and more, and declares `Sitemap: https://praca.by/sitemap.xml`. `allowed()` leaves `/sitemap.xml`, its files and `/vacancy/<id>/` open. No `Crawl-delay`; the run paces itself at 2 s.
- **The sitemap index** (15:44:55Z) names 169 files. `sitemap-card-vacancies.xml.gz` holds the current cards; the archive is in `sitemap-card-vacancies-archive*.xml.gz`, and `sitemap-vacancies.xml.gz` lists 49 999 catalogue addresses (`/catalogue/vacancies/<slug>…`), not cards. No résumé file is read.
- **A card** (`/vacancy/749053/`, 15:45:26Z, 111 632 B): one JSON-LD `@graph` behind `//<!--`, with the `Organization` and the `JobPosting` — title, `datePosted`, `validThrough`, `jobLocation.address`, `employmentType`, `baseSalary` (BYN, MONTH).

## The adapter

```
python3 skills/job-scan/scripts/pracaby.py list [--ads N] [--limit N]
```

- **One request** for `sitemap-card-vacancies.xml.gz`; only `https://praca.by/vacancy/<id>/` addresses are kept from it, and the others are counted and never asked.
- **Then the newest cards by `lastmod`**, one page each, **up to `--ads` (default 40)** at 2 s. Every run says the bound against the count the sitemap lists. The whole board (9 634 on 2026-12-23) is not read: one page per card at the host's pace is hours of requests.
- The address guard refuses anything but the sitemap file and a card, before sending.
- **The record:** id, address, title, employer, place (locality, region), country BY, posted and closing day, employment type, salary minimum, maximum, currency and period. A card past its closing day is counted and not emitted. The description is not kept.
- **Exits:** 2 the sitemap fails or does not read; 6 a card does not read; 7 off by default, a refused rule, a refused address or `--ads` below 1; 8 unreadable rules.

## The measurement of 2026-12-08

**Named by the Belarus page («Généraliste biélorusse de second rang»), measured
2026-12-08 by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1783 (under #949).** Not in `hh.md`'s hosts; its pages
name no `hh.ru` host.

```
rules        /robots.txt                   200, 2 777 B — `*`: Disallow /search/vacancies, /region/vacancies,
                                           /*?$, /resume/, /employer, /applicant …; Sitemap declared
the root     /                             200, 105 KB — links /catalogue/vacancies/<n>/, /vacancy/<n>/
             /vacancies/                   404
             /catalogue/vacancies/         200, 72 016 B — «Каталог вакансий», categories, no count, no advert
```

## What would make it buildable

A list of the whole board that the rules leave open — not found. Each category
has its own list (`/catalogue/vacancies/<n>/`, paged and open), but the categories
are a partition we cannot verify, and **no sum of categories stands for the
board**. The declared sitemap (not read) may enumerate the vacancies.

## Not established

- ~~Whether the sitemap lists the vacancies, and how many.~~ Settled on 2026-12-23: `sitemap-card-vacancies.xml.gz`, 9 634 cards (above).
