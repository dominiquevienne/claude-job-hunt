# Board adapter — Буду (`budu.jobs`, Russia): IT and digital vacancies published by employers — **`budu.py`: every vacancy the sitemap lists, from its own page's JobPosting, against the list's count (24)**

<!-- verified: 2026-12-24 -->

<!-- hosts: budu.jobs -->
<!-- script: budu.py -->
<!-- countries: RU -->
<!-- terms-read: none-found · https://budu.jobs/docs/agreement · 2026-12-23 -->
<!-- content: measured · **2026-12-24: `/vacancies` (200, 09:22:35Z) states «Вакансии ( 24 )» and renders the first 10 (each twice, for two layouts); `/sitemap.xml` (200, 09:23:44Z, 833 139 B) lists exactly 24 `/vacancy/<uuid>` addresses (lastmod 2026-11-24 to 2026-12-24), the 10 shown among them, beside 7 774 company pages; one vacancy page (09:24:02Z) carries a JSON-LD JobPosting** · 2026-12-24 -->
<!-- witness: the list's own «Вакансии ( 24 )», against the sitemap's 24 vacancy addresses · 2026-12-24 -->

**What it is:** A Russian board for IT and digital jobs. Employers publish their vacancies on company pages (`/c/<company>`), and the board gathers them at `/vacancies`. It was attested by a link in Lifehacker's list of Russian job sites (2026-12-23, #2796).

**`budu.py list [--limit N]`** reads three things:
1. the list `/vacancies`, for its stated count;
2. the sitemap the rules declare, for every vacancy address (`/vacancy/<uuid>`);
3. each vacancy page, for its JSON-LD `JobPosting`.

**Why not the list alone:** it server-renders only its first 10 cards. The rest load behind «Показать еще» through the app's own calls, and `robots.txt` refuses `/rest/`. The sitemap lists them all: on 2026-12-24 that was 24, the stated 24. A run says what it read against the count, and says so when the sitemap and the list disagree.

**The record** (the vacancy page's JobPosting):
- id (the uuid), address, title, employer, the day posted, the day it is valid through;
- the place (`addressLocality`, often null);
- the country as the posting names it («Россия» → RU; another name is kept as printed and the country left null, never guessed);
- the employment types given (often `[null]`, emitted as an empty list).

**A vacancy past its `validThrough` is counted apart and not emitted, and so is a vacancy page that has gone (404/410).**

**The rules** (`robots.txt`, read 2026-12-24 at 09:22:32Z, 171 B): `*` refuses `/rest/`, `/hr/`, `/admin/`, `/candidate/` and `/cv/p/`, with a `Clean-param` on `/vacancy/*`. The list, the sitemap and the vacancy pages are open. The script asks the guard for `claude-user` and sends under that name, at 2 s.

## Terms of use

**`none-found`, which is not a permission.** The footer's «Пользовательское соглашение» links `/docs/agreement`. On 2026-12-23 (~14:45Z, in a tab, before any list page) both it and `/docs` rendered «Страница не найдена :(». The served HTML carries no text, and the app's bundle holds no agreement.

The site's banner reads «Все системы и данные успешно восстановлены после повреждений в дата-центре…»: the documents may not have come back after a data-centre restore. `h.careers/offer`, also linked, belongs to another service (Эйч) and is not the board's agreement.

**The terms are to be read again on 2026-12-30** (deferred task). If they forbid automated access, this board goes off by default (Q46/Q48).

**Traps:**
- The list renders each card twice, once per layout: count distinct uuids, not links.
- The sitemap holds 7 774 company pages beside the vacancies. They are never read.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-23 (rules, root, the terms address) and 2026-12-24 (rules, list, sitemap, one vacancy page). The script has never been run against the site.

**Ticket:** #2796 (adapter).

**Never:** `/rest/`, an account, a CV (`/cv/`), a candidate or HR section, a company page, a contact.
