# Board measurement — Civil-service vacancies (gov.kz) (`www.gov.kz`, Kazakhstan): the Agency for Civil Service Affairs — **10 notices a page, 278 pages, most of them past; plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.gov.kz -->
<!-- script: none -->
<!-- countries: KZ -->
<!-- terms-read: none-found · https://www.gov.kz/org/qyzmet/vacancies/1?lang=en · 2026-12-10 -->
<!-- content: measured · **`/org/qyzmet/vacancies/1?lang=en` (200, 08:42:16 UTC) gives 10 notices and page 2 gives 10 others, none in common; the pager goes to 278; page 273 is of April 2025** · 2026-12-10 -->
<!-- witness: the page's own «Published vacancies: 60», which its 278 pages do not explain · 2026-12-10 -->

**What it is:** The vacancies page of Kazakhstan's civil-service agency, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened for `www.gov.kz`.

**Traps:**
- **It is an archive**: the first notice of page 1 closed on 2026-07-03. Keep only those whose «Deadlines for accepting documents» are still open, and say how many.
- **Internal competitions are mixed in**: they are for serving officials. Count them apart.
- The page says that the contests now run on `eqyzmet.gov.kz`: read the same evening, below.
- Other agencies may have the same page on this host: not looked at.
- **Terms:** no page of terms was found; the footer's «Terms and explanations» is a glossary (read on 2026-12-10).

**The live portal, `eqyzmet.gov.kz`**, read in a tab on 2026-12-10 from 20:17Z to 20:18Z, no challenge and no sign-in:

- **Rules:** none could be read. `/robots.txt` answers 200 with the page of the application (21 534 bytes), so nothing is refused and nothing is certain.
- **Terms:** no link to any was found on the home page or the help page; the footer only says «Бүкіл құқықтар қорғалған» (all rights reserved).
- **List:** `https://eqyzmet.gov.kz/#/main/vacancy/actual` announces 1 336 current vacancies and 82 232 in the archive. The first page shows 5: all published on 10.12.2026, all taking applications from 14.12 to 15.12.2026, all «Жалпы конкурс» (general competition).
- **A card gives:** the post, its category, the body, the average pay, the requirements, the publication date, the window for applications.
- **Short windows:** two days on the five read, and they open after the publication. Keep both dates.
- **Where the rows come from:** a POST to `/api/vacancies/common` on the same host, with no token, key or copied header. Our client sent the page’s own request at 20:25Z, `{"pageNumber":0,"size":5,"filter":{"stateId":[2],"isTester":false}}`, and got 200 with `totalElements` 1 336; pages 0 and 1 share no `id`. `stateId` 2 is the current list; the page asks for 3 and 4 as well.
- **Fields:** `id`, `code`, `organisation`, `subdivision`, `category`, `vacancyRegion`, `vacancyEducation`, `qualityNote…`, `profnoteRu`/`profnoteKz`, `salaryMin`, `dateOpen`, `vacanciesDateStart`, `vacanciesDateEnd`. The names of all 232 fields were read. `contactEmail`, `contactPhone` and the body’s own `email` and `phoneNumber` are contacts: never emit them.
- **Dates carry `+05:00`:** the page showed 09.12 in a browser set to Swiss time, where the answer says 2026-12-10. Keep the date as the answer writes it.

**Ticket:** #2284 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
