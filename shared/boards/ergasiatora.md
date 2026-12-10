# Board measurement — Ergasiatora (`ergasiatora.gr`, Greece): a site that writes up vacancies as articles — **20 a page, 2 472 pages back to 2017, plain HTTP; no total**

<!-- verified: 2026-12-10 -->

<!-- hosts: ergasiatora.gr -->
<!-- script: none -->
<!-- countries: GR -->
<!-- terms-read: none-found · https://ergasiatora.gr/ · 2026-12-10 -->
<!-- content: measured · **`/aggelies-ergasias` (200, 08:40:36 UTC) gives 20 articles and `/aggelies-ergasias/page/2` 20 others, none in common; page 2 covers 6 to 8 December 2026, the last page 2017** · 2026-12-10 -->
<!-- witness: none: no total is stated, and the pages are an archive · 2026-12-10 -->

**What it is:** A Greek jobs-news site, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The articles are `NewsArticle`, not adverts**: the employer is often just «εταιρεία» and there is no closing date. Say what is missing.
- Its tags suggest that some are relayed from `skywalker` and from public notices: never sum.
- Recruitment news is mixed in («90 προσλήψεις τώρα»): not an advert.
- **Terms:** only a privacy policy is linked; no terms were found (2026-12-10).

**Ticket:** #2248 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
