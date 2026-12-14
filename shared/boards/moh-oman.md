# Board measurement — Ministry of Health, Oman: notices (`moh.gov.om`, Oman): the health ministry's notices — **nothing newer than 18 August 2025, vacancies mixed with result lists: 0 open vacancies established**

<!-- verified: 2026-12-14 -->

<!-- hosts: moh.gov.om -->
<!-- script: none -->
<!-- countries: OM -->
<!-- terms-read: none-found · https://moh.gov.om/ar/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 01:31:31 UTC: the «الشواغر» tab (`?c=Vacancies`, 11 pages of 8) is alive, but its 16 entries on pages 1 and 2 (2026-10-04 to 2026-12-07) are all lists of names, none a call for applications** · 2026-12-14 -->
<!-- content: indeterminate · **the notices page (200, 08:38:45 UTC) gives 8 a page over 24 pages, `?p=2` gives 8 others, none in common; the newest is dated 18 August 2025, so 0 recent notices** · 2026-12-10 -->
<!-- witness: none: no open vacancy was established · 2026-12-10 -->

**No terms of use found**, 2026-12-10: The home page links an open-data policy on another government host (opendata.gov.om), which redirected our client and was not read; no terms for this site.

**What it is:** The Omani health ministry's notices, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Lists of accepted candidates share the page: they may carry names and are never opened.**
- The notice opened has no text, only a PDF.
- A later dated re-read says whether the page is still used.

## The «vacancies» tab, in a real tab

**Read by `code` in a real tab on 2026-12-14, 01:31:31–01:31:43Z, for #2239, navigation only, no challenge.** The rules (2026-12-14) refuse only technical folders (`/umbraco/`, `/bin/`, `/config/`…).

- The home page's own link «الإعلانات» leads to the notices, which open on the «خدمات» (services) tab. **The 2026-12-10 reading, newest notice 18 August 2025, was of a list without the vacancies tab.**
- **The «الشواغر» (vacancies) tab** is the page itself, served with `?c=Vacancies` and paged with `?p=N` over 11 pages, 8 a page. No script request carries the list.
- **Its 16 entries on pages 1 and 2, dated 2026-10-04 to 2026-12-07, are all lists of names**: candidates called to interview or accepted for a post. None is a call for applications. None was opened, because they carry names.

**No route, and why:** the page is alive, but what it publishes is the outcome of recruitment, never an open vacancy. A dated re-read that finds a call for applications among the entries reopens the question.

**Ticket:** #2239 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
