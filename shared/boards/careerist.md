# Board adapter — Карьерист.ру (`careerist.ru`, Russia), a general job board: **`careerist.py` reads the site's own GET search for a text, against the count its heading states** — off by default, its terms forbid scripts and robots

<!-- verified: 2026-12-23 -->

<!-- hosts: careerist.ru -->
<!-- script: careerist.py -->
<!-- countries: RU -->
<!-- terms-read: forbids-automation · https://careerist.ru/news/infolicense/ · 2026-12-23 -->
<!-- terms: forbids-automation · § 9.7 · 2026-12-23 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script**: `/search/?category=vacancy` (14:12:04Z) states «163462 вакансии в Москве», and `…&text=python` (14:12:39Z) states «297 вакансий: Python в Москве» with 30 cards and a next link to `/jobs-python/?page=2`. `careerist.py`'s parser reads 30 of 30 and 25 of 25 cards on those two saved bodies. No live run of the script was made: the bypass of its off-by-default guard for the single reading Q56 allows was refused by the session's auto mode · 2026-12-23 -->
<!-- witness: the search's `<h1>` «N вакансий: <text> в <region>» — 297 for `python` in Moscow · 2026-12-23 -->

**Found by the RU coverage pass of 23.12** (issue #2794), through a link in Lifehacker's list of Russian job sites (`lifehacker.ru/sajty-poiska-raboty/`). The site's own heading says «Более 150 000 компаний ждут Ваше резюме».

## Refused in writing by the publisher

The agreement «Соглашение по содействию в трудоустройстве», linked from every page's footer (not from the root's header, which links only the privacy policy), § 9.7:

> «Не допускается использование программных средств (скриптов, роботов) для считывания информации с Сайта.»

In English: the use of software (scripts, robots) to read information from the Site is not allowed.

<https://careerist.ru/news/infolicense/>, read 2026-12-23. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: § 5.1.6 also forbids any software or procedure to navigate or search the site other than its built-in search engine and ordinary public browsers

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.careerist.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `careerist.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## Rules

`careerist.ru/robots.txt` (14:09:35Z, 474 B, two groups): the `*` group leaves the search open. No `Crawl-delay`; the run paces itself at 2 s.

## The route

- **The search form** is a GET (Q88): `/search/?category=vacancy&text=<text>` (also `onlytitle`, `alltxt`). The city filter takes numeric region ids filled in by JavaScript; this script does not set one, and **the site chooses the region itself** (Moscow, from this machine). The heading names the region applied, and the run prints it.
- **The filter reduces:** 163 462 without a text, 297 for `python`.
- **The answer** is rendered on the server: an `<h1>` «N вакансий: <text> в <region>», then 30 cards a page, `<div class="list  send-res-from-catalog-container " id="<id>">`, then a pager whose links lead on (`/jobs-python/?page=2`, …).
- **Each card** carries:
  - the day without a year («13 Декабря»);
  - the company (or «Партнерские Вакансии», the site's reposts);
  - the title, `a.vacancyLink` → `/vakansii/<slug>-<id>.html`;
  - the place (with the metro station);
  - the salary when stated;
  - an excerpt.

## The adapter

```
python3 skills/job-scan/scripts/careerist.py list --text <text> [--pages 15] [--limit N]
```

- **The walk:** follows the next page the pager gives, and nothing else, until there is none or the `--pages` bound (said, exit 0).
- **The count:** the distinct vacancies are held against the heading's N. Fewer is partial (exit 6).
- **The record:**
  - id, address (never opened), title (the search highlight removed), and company (None for reposts, flagged `partner`);
  - place, salary as written;
  - **the day: the year is the latest that is not in the future**.
  - The excerpt is not kept.
- **Exits:**
  - 2: an HTTP error, no heading, or no card while the heading states some.
  - 6: a card without its title or its own address, or fewer than N.
  - 7: a refused rule, or a missing text.
  - 8: unreadable rules.
