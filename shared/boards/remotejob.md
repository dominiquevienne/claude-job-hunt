# Board adapter — Remote-job.ru (`remote-job.ru`, Russia), remote-work vacancies: **`remotejob.py` reads the site's own GET vacancy search for a text, against «Найдено вакансий: N»**

<!-- verified: 2026-12-23 -->

<!-- hosts: remote-job.ru -->
<!-- script: remotejob.py -->
<!-- countries: RU -->
<!-- terms-read: no-clause · https://remote-job.ru/article/agreement · 2026-12-23 -->
<!-- content: measured · **`remotejob.py list --text python`, 2026-12-23 14:27:44–14:29:25 UTC, exit 0: 1 008 vacancies read on 51 pages, the site states 1 008 — equal**; a company on 1 008, a salary on 282, a day on 259 (2026-12; the site prints no day on older vacancies) · 2026-12-23 -->
<!-- witness: «Найдено вакансий: N» on the search page — 21 346 without a text, 1 008 for `python` · 2026-12-23 -->

**Found by the RU coverage pass of 23.12** (issue #2795), through a link in Lifehacker's list of Russian job sites (`lifehacker.ru/sajty-poiska-raboty/`).

## Rules and terms (2026-12-23)

- **Rules** (14:09:36Z, 470 B, `server: ddos-guard`): the `*` group leaves `/search` open. No `Crawl-delay`; the run paces itself at 2 s.
- **DDoS-Guard answered 200** to every request of the day, with no challenge. A challenge page would carry no «Найдено вакансий», and the run stops on it (exit 2) without clicking anything.
- **Terms:** the root (14:10:01Z) links `/article/agreement` (14:10:27Z). It covers deals between customers and contractors, and their arbitration. Nothing names automated access, copying or reuse: `no-clause`.

## The route

- **The search form** is a GET (Q88): `/search?search[query]=<text>&search[searchType]=vacancy`. The same form searches résumés, tasks and portfolios. **This script asks for vacancies only, and its address guard refuses any other type before sending.**
- **The filter reduces:** 21 346 without a text, 1 008 for `python`.
- **The answer** is rendered on the server: «Найдено вакансий: N», then 20 `div.vacancy_item` a page, then a pager `…&page=N`.
- **Each card** carries:
  - `/vacancy/show/<id>/<slug>`;
  - the title, with « (удаленная работа)» appended and the query highlighted;
  - the day with its year («22 декабря 2026,»), **left empty by the site on older vacancies** (749 of 1 008 for `python`) and on pinned ones;
  - the company;
  - the salary in an `<h3>` («з.п. не указана» when none);
  - an excerpt.

## The adapter

```
python3 skills/job-scan/scripts/remotejob.py list --text <text> [--pages 60] [--limit N]
```

- **The walk:** follows the pager's link to the next page only, until there is none or the `--pages` bound (said, exit 0).
- **The count:** the distinct vacancies are held against N. Fewer is partial (exit 6).
- **The record:** id, address (never opened), title (the suffix and highlight removed), company, day (None when the site prints none), salary as written, `place: remote`. The excerpt is not kept.
- **Exits:**
  - 2: an HTTP error, no «Найдено вакансий» (a changed page or a challenge), or no card while N > 0.
  - 6: a card without its address or title, or fewer than N.
  - 7: a refused rule, a missing text, or an address that is not a vacancy search.
  - 8: unreadable rules.
