# Board adapter — Civil Service Council of Mongolia (`se.csc.gov.mn`, «OPEN-EXAM»): the selection announcements that fill the civil service's vacant posts — **6 257 published positions read on 13 pages of 500 on 2026-12-20, 240 open to registration emitted, from 134 organisations**

<!-- verified: 2026-12-20 -->

<!-- hosts: se.csc.gov.mn -->
<!-- script: csc_mn.py -->
<!-- countries: MN -->
<!-- terms-read: none-found · https://se.csc.gov.mn/help · 2026-12-20 -->
<!-- content: measured · **`csc_mn.py list`, 2026-12-20 13:52:32Z–13:53:05Z, exit 0: 13 pages of 500, 6 257 positions, the API stating 6 257; set aside 5 980 whose registration had ended, 33 withdrawn, 4 met twice; 240 open positions emitted, from 134 organisations, closing 2026-12-21 to 2027-01-08** · 2026-12-20 -->
<!-- witness: `count` of `GET /api/v1/portal/job_position/list`, every published position; the page itself states «Зарлагдсан ажлын 1096 зар байна» (1 096 on 2026-12-20), by a filter not established · 2026-12-20 -->

**The State recruitment portal of Mongolia.** The Civil Service Council (Төрийн албаны зөвлөл) publishes the selection announcements of the central and local administrations on it: «Сул орон тоог нөхөх сонгон шалгаруулалтын зар». Added by issue #2589, step 2 of the pilot's order of 2026-12-20 (the State's recruitment portal, country by country).

**How the address was found:** `www.csc.gov.mn` is named by a parliament forum document and a Cabinet Office report in the search results. Its root links `web.csc.gov.mn`, whose menu links the announcements to `se.csc.gov.mn`. Nothing was composed.

**Rules:** `se.csc.gov.mn/robots.txt` answers 404 (13:49:27Z), so there are certainly no rules. `web.csc.gov.mn` also answers 404; `www.csc.gov.mn` answers with a 1-byte file.

**Terms:** none found. The site links no terms page, and `/help` holds video guides only (read in a tab, 2026-12-20). Class `none-found`.

## The adapter

- **The route is the list the site's page loads**: `GET /api/v1/portal/job_position/list?offset=<page>&limit=500`.
  - Pages count from 1, newest first. The answer is `{count, rows}`, and a pass reads to `count`.
  - The list has no search of its own, so `--query` is matched here, on the name, organisation, department and category.
- **The record is a position:**
  - its name and code, grade (`ТЗ-8`), category, employment type and number of posts;
  - the organisation (`masEntity.name`), its sector and department;
  - the announcement (`instruction`): its title, the registration window and the exam day.
  - The ad page is `/view/<id>`. Ids are UUIDs, a few with a suffix (`…-1`).
- **A position is open while its registration is.**
  - One whose `register_end_date` has passed is set aside as closed: 5 980 on 2026-12-20, the list going back to 2025-04.
  - One the site marks `is_open: false` is set aside as withdrawn.
  - An announcement in `POSTPONEMENT` is emitted, tagged «postponed».
  - Days are read in Ulaanbaatar time (UTC+8).
- **The 1 096 the page states** is not any count found in the list: not the 240 open positions, the 498 with an exam to come, or the 1 117 announcements. The witness is therefore the API's `count`.
- **No ad page is opened**, and no file of the announcement (`job_spec_file_id` points to `hrm.csc.gov.mn`).

**Tests**: `tests/test_csc_mn.py`, offline.
