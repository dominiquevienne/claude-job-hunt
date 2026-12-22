# Board adapter — OLX.uz, Работа (`www.olx.uz`, Uzbekistan): the jobs category of the classifieds site — **`olx_uz.py` reads the offers API its pages call to the API's cap of 1 000, OFF BY DEFAULT: its rules refuse automated access, whatever the purpose**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.olx.uz -->
<!-- script: olx_uz.py -->
<!-- countries: UZ -->
<!-- terms-read: forbids-automation · https://help.olx.uz/olxuzhelp/s/article/%D0%BF%D1%80%D0%B0%D0%B2%D0%B8%D0%BB%D0%B0-%D1%81%D0%B5%D1%80%D0%B2%D0%B8%D1%81%D0%B0-olxuz-V14 · 2026-12-10 -->
<!-- terms: forbids-automation · the rule on automated access · 2026-12-10 -->
<!-- content: measured · **one reading under Q56, 2026-12-22 16:05:37–16:06:01Z: `robots.txt`, `/rabota/` and two calls of `/api/v1/offers/?category_id=6` (offset 0 and 50); 65 rows a call (50 organic, 15 promoted), 129 distinct, all `offer_type: offer`, `category.type: job`, `status: active`; title, address, region and creation date on all 129, a company name on 9; `visible_total_count` 1000 = `total_elements`, the API's cap** · 2026-12-22 -->
<!-- content: measured · **52 adverts on `/rabota/` (200, 08:41:15 UTC), 52 on page 2, 1 in common; «более 1 000 объявлений» is all the list says, and the pager stops at 25. The terms, read afterwards, refuse automated access** · 2026-12-10 -->
<!-- witness: the API's `visible_total_count`, 1000 on 2026-12-22, which equals its `total_elements` cap: a floor, not the size of the category; the page said «более 1 000» on 2026-12-10 and «более 150» on 2026-12-22 · 2026-12-22 -->

**What it is:** OLX's Uzbek site. OLX's other countries have their own cards and their own terms; `olx_ua.py` reads the same API for Ukraine.

## Refused in writing by the publisher

> «Запрещается автоматизированный доступ к Веб-сайту»

<https://help.olx.uz/olxuzhelp/s/article/правила-сервиса-olxuz-V14>, read on 2026-12-10 by `ab`. The clause goes on: by anyone, «независимо от цели такого доступа» (whatever the purpose of that access), search engines excepted. Its section number was not recorded; the clause is named by what it says.

In English: automated access to the website is forbidden, whatever its purpose.

No sum of money is set.

**Off by default** (owner, 2026-12-10, Q46; 2026-12-11, Q48: no board stays closed without recourse). A tab that Claude drives is automation too. Until the user writes `boards.olx-uz.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j):
- no request and no tab go to this board;
- the scan report names it as not read, with the clause.

With the line, it is read in the user's name. The refusal stands either way.

## The adapter (2026-12-22, #2300)

Written from **one reading** under the owner's decision of 2026-12-14 (Q56), the line of `hotes-en-pause.txt` lifted by the pilot for it: 4 requests, 16:05:37–16:06:01Z, by `bin/fetch-body.py` as Claude-User.

- **The rules** (`/robots.txt`, 200, 1 575 B): the same as `www.olx.ua`. `/api/v1/offers/` and `/rabota/` are open to `*`; six named `/api/v1/` sub-paths are refused, none of them asked.
- **The list page** `/rabota/` (200, 2.1 MB, no challenge) names its category itself: `category_id` 6, «Работа».
- **The API** `/api/v1/offers/?category_id=6&offset=N&limit=50`: 65 rows a call, because 15 promoted rows ride along; a promoted row can come back on the next call, so rows are kept once by id.
- **The cap:** `visible_total_count` and `total_elements` were both 1000. The walk reads to that cap, 20 calls, and says so on every run: partial by design.
- **What this adapter does not do:** `olx_ua.py` partitions under the cap by region facets. That call was not part of this reading, so it is not made here; a run reads the 1 000 the API pages.

**The record:** id, address (never opened), title, employer only where the poster gave a company name (`user.company_name`), region, city, created, refreshed, valid to, the salary (from/to/currency), job type and timing as labelled. **Never emitted:** the poster's name, the `contact` block, the `description`, the `map`, the photos.

**A row of another kind than a job offer** is counted and not emitted; none was among the 129. A row that does not read is named and makes the run partial.

**Never:** an account, a CV or a job-seeker section, a contact.
