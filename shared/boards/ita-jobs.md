# Board adapter — Armenia, ITA Jobs (`jobs.ita.am`, run by the IT Association of Armenia, every function): **`ita_jobs.py` reads the 12 cards each of the site's own boards shows** — a declared selection; the rest is behind `/api/`, which the rules refuse

<!-- verified: 2026-12-23 -->

<!-- hosts: jobs.ita.am -->
<!-- script: ita_jobs.py -->
<!-- countries: AM -->
<!-- terms-read: no-clause · https://jobs.ita.am/privacy · 2026-12-23 -->
<!-- content: measured · **`ita_jobs.py list`, 2026-12-23 17:18:09–17:18:40 UTC, exit 0: 156 distinct cards on 16 boards, against 1 956 stated open** (8 %); 154 in Armenia · 2026-12-23 -->
<!-- witness: the `/vacancies` title, «(1,956 open)», and each board's own «(N open)» · 2026-12-23 -->

**Found by the AM coverage pass of 23.12** (issue #2841). **The host is attested** by Repat Armenia's guide «Job sites in Armenia», which links `jobs.ita.am`. ITA Jobs is a free site of the IT Association of Armenia, an NGO. It lists vacancies in every function (IT, finance, sales, marketing, HR, design…), gathered from employers' own career pages.

## Rules and terms (2026-12-23)

- **Rules** (17:14:54Z): `*` refuses `/api/`, `/vacancies/browse?*` and `/export`; the rest is open. No `Crawl-delay`; the run paces itself at 2 s.
- **`/llms.txt`** (17:16:13Z) lists the boards. It **asks** automated clients to name their operator in the User-Agent (ours does) and to send one report to `/bot-report`. It calls this «a request, not a condition of access». **This tool sends no report**: that would be a message on the user's behalf, and it is the user's choice.
- **Terms** («Privacy & Terms», `/privacy`, 17:16:26Z): no clause on robots, scraping, copying or AI → `no-clause`.

## The route

- **The boards the site names:** `/vacancies` (every function), `/vacancies/remote`, `/vacancies/junior` and 13 function pages (`it`, `software`, `qa`, `data`, `product`, `analysis`, `design`, `support`, `operations`, `marketing`, `sales`, `finance`, `hr`).
- **Each board** states its open count in its title, e.g. «HR jobs in Armenia (45 open)» (`/vacancies/junior` states none). It shows **12 cards**, «work in Armenia first, then newest». The rest loads through `/api/` or `/vacancies/browse?*`, both refused by the rules, so never asked.
- **The sitemap** lists 12 896 `/jobs/` addresses with no `lastmod`, far more than the 1 956 open. It is not used.
- **A card** has the title, `/jobs/<uuid>`, the employer (a `/companies/` link or plain text), place and mode («Armenia · On-site», «Remote · Armenia»), the salary as printed (none of the 156 states a figure), seniority and function tags, and its age («added 4 days ago»).

## The adapter

```
python3 skills/job-scan/scripts/ita_jobs.py list [--board NAME ...] [--limit N]
```

- **All 16 boards by default**, one request each, deduplicated by id. Every run prints each board's «shown/stated».
- No job page is opened. The address guard refuses anything but the 16 boards before sending.
- **The record:** id, address, title, employer, place, country AM when the place names Armenia, salary text, tags, age as printed.
- **Exits:** 2 a board fails or changed; 6 a card without title or employer; 7 a refused rule, address or unknown board; 8 unreadable rules.
