# Board adapter — JOBTOPGUN (`www.jobtopgun.com`, Thailand): a national board — **7 586 positions stated, 30 a page, plain HTTP; `jobtopgun.py` is shipped OFF BY DEFAULT: the publisher refuses robots and scraping in writing (§ 3.3)**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.jobtopgun.com -->
<!-- script: jobtopgun.py -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://www.jobtopgun.com/term · 2026-12-10 -->
<!-- terms: forbids-automation · § 3.3 · 2026-12-10 -->
<!-- content: measured · **one reading under Q56, 2026-12-22 11:28:50–11:29:04Z: `robots.txt`, `/th/jobs` and `/th/jobs?page=2`; 60 posts in 60 `<article>`, 60 distinct, all dated 2026-12-22, every title, employer and type read, the place on 59 and the salary on 46; the adapter applied offline to those two bodies read 60 of 60** · 2026-12-22 -->
<!-- witness: the list's own «งานทั้งหมด 7,586 ตำแหน่ง» (7 586 on 2026-12-22, 7 517 on 2026-12-10); the home page claims «more than 100,000», which the list does not support · 2026-12-22 -->

## Refused in writing by the publisher

> «ห้ามผู้ใช้บริการใช้โปรแกรมดึงข้อมูล (Screen Scraping) การทำเหมืองข้อมูล (Data Mining) โรบอต (Robots) หรือเทคนิคการรวบรวมข้อมูล (Data Gathering) ในลักษณะเดียวกันหรือใกล้เคียง …»

<https://www.jobtopgun.com/term>, § 3.3, read 2026-12-10 at 18:09Z by `bin/fetch-body.py`.

In English: users must not use screen scraping, data mining, robots, or any similar data-gathering technique, without the publisher's prior written consent.

No sum of money is set.

**Off by default** (owner, 2026-12-10, Q46; 2026-12-11, Q48: no board stays closed without recourse). A tab that Claude drives is automation too. Until the user writes `boards.jobtopgun.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j):
- no request and no tab go to this board;
- the scan report names it as not read, with the clause.

With the line, it is read in the user's name. The refusal stands either way.

## The adapter (2026-12-22, #2191)

**Written from one reading** (owner, 2026-12-14, Q56). The pilot lifted the host's pause line for the rules and the list's first two pages, 11:28:50–11:29:04Z, then put it back.

**The rules** (2026-12-22, 11:28:50Z):
- `User-Agent: *` allows `/` and `/jobs/`.
- It refuses `/api/`, `/auth/`, sign-in, profiles, saved jobs and applications.
- `CCBot` is refused everything, and `Google-Extended` is allowed.
- `allowed()` permits `/th/jobs` and `/th/jobs?page=2`, certain.

**What it reads:**

```
python3 skills/job-scan/scripts/jobtopgun.py list [--limit N] [--pages 20]
```

- **The walk:** `/th/jobs`, then `/th/jobs?page=N` while the page links the next one, up to `--pages` pages. The default is 20 pages, 600 posts. The total is stated on every page, «งานทั้งหมด 7,586 ตำแหน่ง», about 253 pages. **Partial by design:** the run says how many pages it read against that total.
- **Each post** is an `<article aria-label="<title> at <employer>, <province>">`. It holds:
  - the address `/th/jobs/<id>` (`j303273-2`);
  - the employer (`/th/companies/…`);
  - the province (`/th/jobs/in-<province>`);
  - the employment type;
  - the salary when stated;
  - `<time dateTime="YYYY-MM-DD">`.

  The list's `ItemList` JSON-LD gives only the address and title. The `JobPosting` with `validThrough` sits on the post page, which is **never opened**.
- **Exits:**
  - 2: no stated total, no post on the first page, or an HTTP error.
  - 6: a post does not read, or the list ended short of its total.
  - 7: the user's line is absent, a rule refuses, or an address is not a list page.
  - 8: unreadable rules.

**Not read:**
- the sitemap (156 snapshot files that keep closed adverts);
- the English addresses (`/en/jobs/…`), which double the Thai ones;
- accounts, CVs, applications, contacts.
