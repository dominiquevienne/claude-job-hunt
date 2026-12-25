# Board adapter — Turkmenistan's employment portal (`mlsp.gov.tm`, Ministry of Labour and Social Protection): **`mlsp_tm.py` reads its vacancy list newest first, cut by age** — old posts stay listed and carry no deadline

<!-- verified: 2026-12-23 -->

<!-- hosts: mlsp.gov.tm -->
<!-- script: mlsp_tm.py -->
<!-- countries: TM -->
<!-- terms-read: none-found · https://mlsp.gov.tm/ · 2026-12-23 -->
<!-- content: measured · **`mlsp_tm.py list`, 2026-12-23 17:00:55–17:02:15 UTC, exit 0: 400 vacancies read on 40 pages, posted 2026-11-27 to 2026-12-21**, stopped at `--pages 40`; the pager's last page 559; Balkan 190, Daşoguz 94, Lebap 76, Mary 33, Aşgabat 4 · 2026-12-23 -->
<!-- witness: none — the site states no count; the pager's last page (559, 10 a page) is the only figure · 2026-12-23 -->

**Found by the TM coverage pass of 23.12** (issue #2837). **The host is attested by an official page**: the Turkmen embassy in Armenia's «Employment tools and labor market prospects in 2026» (`armenia.tmembassy.gov.tm/en/news/156913`, read 16:59:04Z). It describes the Population Employment Portal «on the basis of the ministry's official website» and links `https://mlsp.gov.tm/`.

## Rules and terms (2026-12-23)

- **Rules** (16:59:13Z, 24 B): `User-agent: *` / `Disallow:` (empty), so everything is open. No `Crawl-delay`; the run paces itself at 2 s.
- **Terms:** none are linked from `/`, from `/portal`, or from `/about_vacancy_portal` (which lists the portal's functions): `none-found`.

## The route

- **`/filter_vacancies`**: rendered by the server, 10 cards a page, newest first, paged by `?page=N` (559 pages on 2026-12-23). A **GET** form filters it (Q88); this script sends no filter.
- **A card** has the address `vacancy/<id>`, the title (`h4`), the pay («2164 TMT»), an employer line (`p.cardBlueValue`, empty on all 400 read), the place, and the posted day («Çap edilen senesi: 21.12.2026»).
- **Old posts stay listed:** the last page (`?page=559`, 16:59:58Z) holds 7 cards posted on 11.08.2023.
- **A vacancy page** (`/vacancy/10866`, 17:00:06Z) adds field, full title, number of posts, education, street address, hours and experience. It has **no deadline and no status**, and its contacts are shown only after login. It is never opened by the script.

## The adapter

```
python3 skills/job-scan/scripts/mlsp_tm.py list [--days N] [--pages N] [--limit N]
```

- **Newest first, cut by age:** the walk stops at the first card posted more than `--days` (default 60) before today, at `--pages` (default 40), or at the end of the list. Every run says which cut stopped it. On 2026-12-23 about 16 posts a day appeared, so 40 pages reached 26 days back.
- The address guard refuses anything but the list pages before sending.
- **The record:** id, address, title, pay as printed with its amount and currency (TMT) when it is a figure, the employer when the card names one, place, posted day, country TM.
- **Exits:** 2 a page fails or changed; 6 a card without address, title or posted day; 7 a refused rule or address, or a bound below 1; 8 unreadable rules.
