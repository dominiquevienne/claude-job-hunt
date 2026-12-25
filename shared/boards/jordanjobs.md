# Board adapter — Jordan Jobs Network (`jordanjobs.net`, Jordan): the list its own site renders, **2 016 of the 2 016 it states (2026-12-09)**, Sajjil's re-posts pointed at Sajjil by its own id (#1901)

<!-- verified: 2026-12-09 -->

<!-- hosts: jordanjobs.net -->
<!-- script: jordanjobs.py -->
<!-- countries: JO -->
<!-- terms-read: no-clause · https://jordanjobs.net/ar/terms · 2026-12-10 -->
<!-- content: measured · **`jordanjobs.py jobs` read 2 016 of the 2 016 the list states, 168 pages of 12, 2026-12-09 08:36:28–08:42:06Z: 143 re-posts of Sajjil (`same_as: sajjil:<id>`), 7 of Marriott's careers, 1 866 the site's own.** · 2026-12-09 -->
<!-- witness: the list's own summary `#jj-results-summary` («2,016 وظيفة حسب بحثك») · 2026-12-09 -->

**Named by the Jordan page** («à instruire», 02.09.2026: twelve empty `Sitemap:`). **Rules
changed since:** `/robots.txt` 200 (08:27:24Z, 656 B): `Allow: /`, refuses `/admin`,
`/{ar,en}/account/` and the `ajax` paths, no `Crawl-delay`, four `Sitemap:`, two of them job
feeds (`/ar/feed/jobs`, `/en/feed/jobs`, 20 items each). 2 s between requests are ours.

## Shipped 2026-12-09 — `jordanjobs.py` (#1901)

**The route:** `/ar/jo/jobs?page=N`, twelve `article.jj-job` cards a page. Each card gives the
title, the advert's address, the employer (absent on some cards), the place («عمان، الأردن»)
and the type.
- **The count:** the summary states the total, and the run reads against it (equal, or exit
  6 with the gap).
- **The pager** is a sliding window that never names its last page. Page 169 answers **404**,
  which is the list's end.
- **The list slides while it is walked:** a first run the same morning read 1 997 distinct of
  2 016 cards, with 19 seen twice. The adapter re-reads from page 1 at the end while that
  brings new adverts.

**It republishes Sajjil (`sajjil.md`, #1790) by Sajjil's own id.** A slug `sajjil-<id>` is the
Ministry platform's opportunity `<id>`: 17 of 17 feed items matched the `sajjil.py` run of
2026-12-08 by id and employer, and 142 of the first run's 143. Those rows are **emitted** with
`same_as: "sajjil:<id>"`, so a sweep that runs both boards can drop the duplicate. *(Sajjil is withdrawn since 2026-12-24, owner Q96: its terms could not be read. Those rows are this board's own until it returns.)*
`marriott-<id>` rows name `republished_from: "Marriott careers"`.

**No closing date on the site's own adverts:** their JobPosting carries `datePosted` and no
`validThrough` (two read). The Sajjil re-posts carry Sajjil's. The list is the site's
statement of what is open.

**The list's age label is not carried:** a card read «منذ 6 سنوات» (six years ago) on an
advert whose JobPosting says `datePosted` 2025-10-17 and `validThrough` 2027-03-01, with
«قدّم الآن» on its page. 116 cards of the first run stated an age in years.

No advert body is read, so no contact is carried.
