# Board adapter — ThaiJob (`www.thaijob.com`, Thailand): a national board — **529 vacancies stated, 20 a page, newest first, old adverts kept on the list; `thaijob.py` is shipped OFF BY DEFAULT: the terms name web spiders and data collection among forbidden uses**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.thaijob.com -->
<!-- script: thaijob.py -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://www.thaijob.com/terms-of-service.php · 2026-12-10 -->
<!-- terms: forbids-automation · (9) · 2026-12-10 -->
<!-- content: measured · **one reading under Q56, 2026-12-22 11:55:04–11:55:33Z: `robots.txt`, `/search.php` and its page 2; 40 adverts in 40 `div.item`, 40 distinct, dated 2026-12-22 back to 2026-12-18, every title, employer, place and day read; the adapter applied offline to those two bodies read 40 of 40** · 2026-12-22 -->
<!-- content: measured · **`/search.php` (200, 08:17:48 UTC) gives 20 adverts and a pager to 27; page 2 gives 20 others, none in common; page 27 shows dates from January 2026 back to March 2020** · 2026-12-10 -->
<!-- witness: the list's own «ตำแหน่งว่าง 529 ตำแหน่ง» (2026-12-22) and its pager to 27; the home page claims «more than 10,000», which the list does not support · 2026-12-22 -->

## Refused in writing by the publisher

> «เพื่อส่งข้อมูลที่ไม่พึงประสงค์ การหลอกลวงบนอินเตอร์เน็ต ข้ออ้าง เว็บสไปเบอร์ การรวบรวมข้อมูล»

<https://www.thaijob.com/terms-of-service.php>, list of forbidden uses, item (9), read 2026-12-10 at 18:09Z by `bin/fetch-body.py`.

In English: (forbidden) to send unwanted data, internet fraud, pretexting, web spiders, the collection of data.

No sum of money is set.

**Off by default** (owner, 2026-12-10, Q46; 2026-12-11, Q48: no board stays closed without recourse). A tab that Claude drives is automation too. Until the user writes `boards.thaijob.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j):
- no request and no tab go to this board;
- the scan report names it as not read, with the clause.

With the line, it is read in the user's name. The refusal stands either way.

## The adapter (2026-12-22, #2193)

**Written from one reading** (owner, 2026-12-14, Q56). The pilot lifted the host's pause line for the rules, the list's first page and, since its newest advert was current, its second page (11:55:04–11:55:33Z), then put it back.

**The thread of 10.12 had read only the list's last page**, which went back to 2020. On 2026-12-22 the first page was dated that very day.

**The rules** (2026-12-22, 11:55:04Z): `User-agent: *` / `Allow: /`.

**What it reads:**

```
python3 skills/job-scan/scripts/thaijob.py list [--limit N] [--days 60]
```

- **The walk:** `/search.php`, then the same search with `&page=N` as the page links it, 20 adverts a page, newest first.
- **Each advert** is a `div.item`. It holds:
  - `h3.title` with the address `/job/<id>`;
  - the employer (`a.co`). The «ผู้ประกอบการยืนยันตัวตนแล้ว» (verified employer) badge that precedes some names is removed;
  - the place (`div.loc`: province, district);
  - the day (`p.date`, «22 ธ.ค. 69»: the Thai month, and the Buddhist year's last two digits, 2569 − 543 = 2026).
- **Old adverts stay on the list** (back to 2020 on its last page). The walk keeps the adverts of the last `--days` days (60 by default), sets aside and counts the older ones, and stops at the first page whose adverts are all older. The window is said on every run.
- **Exits:**
  - 2: no stated count, no advert on the first page, or an HTTP error.
  - 6: an advert does not read, or the 60-page bound came before the window ended.
  - 7: the user's line is absent, a rule refuses, or an address is not a list page.
  - 8: unreadable rules.

**Not read:**
- the advert pages (their `JobPosting` carries `validThrough`);
- accounts, CVs, the job-seeker section, contacts.
