# Board measurement — USAJOBS (`www.usajobs.gov`, United States, federal): «8186 jobs» open to the public; the site's search is a POST with a token, the official API needs a key (Q42); a declared tab SAMPLE of 225 (#2032)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.usajobs.gov -->
<!-- script: none -->
<!-- route: browser · 225 · 2026-12-09 -->
<!-- countries: US -->
<!-- content: measured · **SAMPLE, not the board: one tab, 2026-12-09, ended before 18:06:04 UTC; `/search/results/` renders «Please refine your search» with no parameters, and a real click on the page's own link «Jobs open to the public» (`/Search/Results?hp=public`) gave «1 – 25 of 8186 jobs»; then a real click on «2» and `click()` on the site's page numbers 3–10 (1.5 s pause) — 225 distinct `/job/<id>` over pages 1 and 3–10, page 2 not captured (read before its render); the site's selection, never the whole board** · 2026-12-09 -->
<!-- witness: the board's own «of 8186 jobs» for «Jobs open to the public» · 2026-12-09 -->

**What it is:** the federal government's official employment site.

**Rules and transport (2026-12-09, `bin/fetch-body.py`, Claude-User):** the guard was taken on each
exact path in a separate step. `robots.txt` (`*`) disallows `/Content/`, `/Scripts/`, `/foresee/` and
`/Service References/`. Its declared `Sitemap: /sitemap.xml` answers **404** (18:03:12Z). `/` returned
200, 62 936 B, at 18:02:34Z, and the form action `/search/results/` returned 200, 318 066 B, at
18:02:54Z: a shell with 0 adverts in the HTML.

**Why it is not a script.** `/js/searchmain.js` (200, 181 079 B, 18:03:01Z), read in read-only mode,
does `fetch("/Search/ExecuteSearch",{method:"POST",headers:{…,RequestVerificationToken:…}})`. A token,
so the stop rule of 08.12 applies. The official API `data.usajobs.gov` needs an **`Authorization-Key`
issued per account**. Whether to request one is the owner's decision (Q42, #2032); nothing has been
created.

**The tab sample:** see `content:`. **No advert was opened.** No advert link carried `target=_blank`,
and there was no sign-in.

**Never:** `/Search/ExecuteSearch` by script, any `RequestVerificationToken`, sign-in or `/applicant/…`,
an advert page.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the home page links «Terms and conditions» on `usajobshelp.opm.gov`, which answered HTTP 403 (5 638 bytes, not saved) at 11:00:28Z. Not read is not forbidden; it goes to the failure review of 2026-12-16.
