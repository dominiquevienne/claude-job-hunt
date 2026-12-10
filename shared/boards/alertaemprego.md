# Board measurement — Alerta Emprego (`www.alertaemprego.pt`, Portugal): a general board — **«4446 Emprego» stated, 12 a page, written pager, plain HTTP, 10 s between requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.alertaemprego.pt -->
<!-- script: none -->
<!-- countries: PT -->
<!-- content: measured · **`/ver-ofertas-empregos` (200, 07:22:29 UTC) states 4446 adverts; its pager goes to 371, which fits 12 a page; pages 1 and 2 share only the 9 promoted adverts** · 2026-12-10 -->
<!-- witness: the site's own 4446; the sitemap holds 1 879 adverts, unexplained · 2026-12-10 -->

**What it is:** A Portuguese board, named by a national guide to job sites. `Crawl-delay: 10`.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **9 promoted adverts come back on every page**: count each id once.
- The sitemap is not the denominator: 1 879 adverts against 4446 stated.
- The `JobPosting` place can be wrong: it says Lisboa where the page says Viseu. Trust the page.
- Foreign jobs and internships are mixed in, with their own filters.

**Ticket:** #2140 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
