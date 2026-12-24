# Board adapter — Busy.az (`busy.az`, Azerbaijan): a general board — **`busy_az.py`, OFF BY DEFAULT: the vacancy list to its stated count (1 223), 24 a page, each card with employer, place and age**

<!-- verified: 2026-12-23 -->

<!-- hosts: busy.az -->
<!-- script: busy_az.py -->
<!-- countries: AZ -->
<!-- terms-read: forbids-automation · https://busy.az/terms-and-conditions · 2026-12-23 -->
<!-- terms: forbids-automation · automated collection of vacancies · 2026-12-23 -->
<!-- content: measured · **Q56 reading, 2026-12-23: `/vacancies` (200, 18:06:23Z) titles «1223 aktiv elan» and holds 24 cards, 8 of them «Premium», with a pager to page 10 and a «next» arrow**; on 2026-12-10 it stated 1 432 · 2026-12-23 -->
<!-- witness: the site's own «1223 aktiv elan» · 2026-12-23 -->

**What it is:** An Azerbaijani general board. Its list carries vacancies of every trade, mostly in Baku.

**`busy_az.py list [--pages N] [--limit N]`** reads `/vacancies`, then `/vacancies?page=2`, `?page=3`… It stops at the first of: no «next» arrow in the pager, the stated count reached, a page with no card it had not read, or `--pages` (60 by default; 1 223 at 24 a page is 51 pages). Every run prints which one stopped it, and how many it read against the count stated.

**The record** (from the card; no advert page is opened): id, address `https://busy.az/vacancy/<id>/<slug>`, title, employer, place as printed, the age as printed («10 saat əvvəl»), whether the card is «Premium», country AZ. **The card gives no date**, only an age, and none is invented. A card that lacks its link, title, employer or place is counted and makes the run partial (exit 6).

**The rules** (`robots.txt`, read 2026-12-23 18:06:18Z): one `*` group. `Disallow: /*?*` closes every query string, and `Allow: /vacancies?page=` reopens the pager **by name**: the publisher keeps it open on purpose. `?lang=` together with `page=` is refused, and so are `/remote`, the private areas and filter or search URLs. The script builds only `/vacancies` and `/vacancies?page=N`, and refuses any other address before sending it.

**Traps:**
- **«Premium» cards are pinned** and come back on later pages: counted once, by id.
- The count moves fast: 1 432 on 2026-12-10, 1 223 on 2026-12-23.
- `/remote` (postings from external sources) is refused by the rules and noindex. It is not read.

## Refused in writing by the publisher

> «Xidmətin məzmununu və ya məlumatlarını (o cümlədən vakansiyaları, CV-ləri, şirkət və əlaqə məlumatlarını) icazəsiz köçürmək, avtomatlaşdırılmış vasitələrlə (botlar, skreypinq və s.) toplamaq, yenidən istifadə etmək və ya onların əsasında məlumat bazaları yaratmaq»

<https://busy.az/terms-and-conditions>, item (b) of the list of what is prohibited; read 2026-12-10, read again 2026-12-23 (18:06:20Z), unchanged. The page says it was last updated on 6 October 2026.

Scope: item (b) of the list of prohibited uses; no penalty is stated.

In English: copying the Service's content or data (vacancies, CVs, company and contact details included) without permission, collecting it by automated means (bots, scraping and the like), reusing it or building databases from it.

No sum of money is named and no clause names AI. The rules file repeats none of it, so `allowed()` cannot see it.

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.busy-az.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `busy_az.py` sends nothing to this site, not even for the rules; the warning quotes the clause above.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10, and on 2026-12-23 in the single Q56 reading (the pilot's lift of 18:05:30Z: rules, terms and `/vacancies`, last request 18:06:23Z). The script has never been run against the site: it is off.

**Ticket:** #2293 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact, `/remote`, a filter or search URL.
