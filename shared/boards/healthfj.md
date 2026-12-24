# Board adapter — Fiji, Ministry of Health & Medical Services, vacancies (`www.health.gov.fj/vacancy/`): **`healthfj.py` reads the JSON route the ministry's own board calls, current jobs by default and the closed archive on request**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.health.gov.fj -->
<!-- script: healthfj.py -->
<!-- countries: FJ -->
<!-- terms-read: no-clause · https://www.health.gov.fj/terms/ · 2026-12-23 -->
<!-- content: measured · **`healthfj.py list`, 2026-12-23 12:58:54–12:58:56 UTC, exit 0: 53 jobs read from the route, 20 open and 33 closed; 20 emitted**, no e-mail address in the output · 2026-12-23 -->
<!-- closure: listing · the route is the only surface: no job has a page of its own, and its PDF advert is never opened. A job is closed by the board's own rule, `manual_closed` or `closes_ts` past `server_time`, which equals the route's `status` field on 53 of 53 (33 closed) · 2026-12-23 -->
<!-- witness: the page's own state rule over `server_time` — 20 open, 33 closed, equal to the route's `status` field on 53 of 53 · 2026-12-23 -->

**Found by the FJ coverage pass of 23.12** (issue #2790). A search result attests the host (`/Portal/new-vacancy`). The ministry publishes its own adverts (`MOHMS N/2026`), while applications go through the State portal `www.recruitmentportal.gov.fj` (#2596, silent to our client). This board is the readable half of that process.

## Rules and terms (2026-12-23)

- **Rules** (12:56:07Z, 66 B): `User-agent: *` / `Allow: /` / **`Crawl-delay: 3`**. `Pace` reads it.
- **Terms** (`/terms/`, 12:56:32Z, read before any list): use the site «only for lawful purposes»; do not disrupt or damage it, or attempt unauthorized access. Nothing names automated access, copying or reuse: `no-clause`.

## The route

- `/vacancy/` (12:56:47Z) is a board from the plugin `moh-vacancy-manager`, rendered on the client from `data-endpoint="https://www.health.gov.fj/wp-json/moh-vacancies/v1/listings"`.
- Its script (12:56:59Z) asks for that address with no parameters and requires `jobs` (a list) and `server_time` (a number).
- **The answer** (12:57:09Z, 50 659 B): 53 jobs, categories `new` 40, `medical` 8, `open` 4, `eoi` 1.
- **Each job** carries `id`, `reference`, `title`, `category`, `location`, `salary` (civil-service band), `positions`, `opens`/`closes` (Fiji time) with `_ts`, `ongoing`, `manual_closed`, `method` (`portal` 52, `email` 1), `application_url`, `advert_url` (17 link a PDF on this host), `form_url`, `role_url`, `emails`, `contact`, `description` (HTML), `note` and `status`.

## The adapter

```
python3 skills/job-scan/scripts/healthfj.py list [--all] [--limit N]
```

- **The state** is the page's own rule, in its order, at `server_time` (never the machine's clock):
  - `closed` when `manual_closed` or `closes_ts` has passed;
  - `upcoming` when `opens_ts` is later;
  - then `ongoing`;
  - `soon` within 7 days of closing, else `open`.
  - One departure: a job without a closing time is `open`, where the script's arithmetic on an empty string would say `soon`.
- **What is emitted:** the current jobs (`open`, `soon`, `ongoing`) by default; `--all` adds the closed archive and the upcoming.
- **The address** is the advert's PDF when the ministry links one on this host, else the board, with the job's reference as fragment. One PDF often carries several jobs, and the fragment keeps the addresses distinct: 53 of 53 on the 12:57:09Z answer.
- **Kept:** the reference, place, salary band, posts, opens/closes, state, method and the portal's address. The description is kept as a length only.
- **Never copied:** the `emails` field (39 of 53) and the `contact` person (1 of 53). The record says so: `withheld_fields` `contact:e-mail` / `contact:contact_details`, and `contacts_withheld`.
- **Exits:**
  - 2: an HTTP error, not JSON, or no `jobs`/`server_time`.
  - 6: a job without its id or title.
  - 7: a refused rule.
  - 8: unreadable rules.
