# Board measurement — Careers.sl (`careers.sl`, Sierra Leone): «32 jobs», 8 adverts server-rendered on the root; `/jobs` is a client shell fed by `api.careers.sl`; adapter to build (#1985)

<!-- verified: 2026-12-09 -->

<!-- hosts: careers.sl -->
<!-- script: none -->
<!-- countries: SL -->
<!-- content: measured · **`/` (200, 213 001 B, 2026-12-09 15:57:39 UTC, Claude-User, no challenge marker) states «32 jobs» and shows 8 adverts `/job/<slug>`; `/jobs` (200, 67 612 B) is a Next.js client shell with no advert link, naming `https://api.careers.sl`; `*` group allows both** · 2026-12-09 -->
<!-- witness: the board's own «32 jobs» · 2026-12-09 -->

**What it is:** a Sierra Leonean job board that says it has run since 2013. It lists jobs, tenders
and «quick jobs».

**The open question:** the full list is drawn from `api.careers.sl`. Before any code, find the
address the page's own code uses, check it against that host's own rules, and report to the
pilot if it is a library's internal call. Until then the route is the root's 8 adverts.
