# Board adapter — CubaJobs (`cubajobs.net`, Cuba): a WordPress WorkScout / WP Job Manager board, read on its own list — `cubajobs.py`, 33 jobs from 20 employers on 2026-12-22 (#2733)

<!-- verified: 2026-12-22 -->

<!-- hosts: cubajobs.net -->
<!-- script: cubajobs.py -->
<!-- countries: CU -->
<!-- terms-read: personal-use · https://cubajobs.net/aviso-legal/ · 2026-12-22 -->
<!-- content: measured · **`cubajobs.py list`, 2026-12-22 11:47:25Z, exit 0: 33 distinct over 3 pages (the pager's highest: 3), 33 emitted, 0 posted more than 60 days ago, 0 undated, 0 unreadable; 20 employers (Movitel, El Gelato, CTB Group, Empresa de Servicios de Auditoría…), posted 2026-11-22 to 2026-12-21.** The board states no total · 2026-12-22 -->
<!-- witness: pager — the highest `cj_job_page` linked (3), every linked page read · 2026-12-22 -->
<!-- route: http · 33 · 2026-12-22 -->

**What it is:** a Cuban job board («La web del trabajo en Cuba»). Its adverts come from mipymes, state companies and
remote employers, mostly in Havana, with pages per province (`/trabajo-en-la-habana/`, `/trabajo-en-santiago-de-cuba/`…)
that filter the same list. Found on 2026-12-22 by a web search during the coverage pass on Cuba. Issue #2733.

## The terms

`/aviso-legal/` (linked from `/`, read 2026-12-22) reserves reproduction and distribution, and limits a user to
personal use:

> «Como usuario, solo puedes hacer un uso estrictamente personal y privado de los contenidos»

In English: as a user, you may make only strictly personal and private use of the contents. Nothing names robots,
scraping or automated means: **`personal-use`, the board runs** (`shared/reading-terms.md`). The reproduction clause
limits storing and publishing, not reading.

## The rules and the name we send

`robots.txt` (11:46:11Z, 200, 170 B, md5 `80c29964c23d`) is Yoast's block: `*` disallows nothing, with one sitemap.
**No `Crawl-delay`**; our `Pace` keeps 2 s. The request goes out under **Claude-User**.

## The route

`/buscar-trabajo/` renders 15 cards a page on the server (`li.job_listing`, the board's own `cj-feed-card` markup), with a
pager of its own: `?cj_job_page=N`. The adapter reads the lowest linked page not yet read, until none is left. The
board states no total, so the witness is the pager: its highest page, with every linked page read.

Each card gives:

- the post id (`data-job_id`, the ledger key) and the job page;
- the title and the employer;
- the place, the contract («Jornada completa», «Freelance», «Teletrabajo»…), the category (from the card's class) and
  the posting date (`<time datetime>`).

WP Job Manager takes an advert off the list when it expires, so the card carries no closing date. A job posted more
than 60 days ago is emitted and counted as likely stale (none on 2026-12-22). A failed page or an unreadable card
makes the run partial (exit 6). A first page with no card is INDETERMINATE (exit 6), not a zero.

The request leaves only for `/buscar-trabajo/` and `?cj_job_page=N` (N ≥ 2). The category and province filters the
root links (`?search_category=`, `?search_location=`) are never sent.
