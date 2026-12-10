# Board adapter — Kommunaljobb (`www.kommunaljobb.no`, Norway): shipped as `kommunaljobb.py` — **the municipalities' board; the sitemap is the walk, and each advert writes its closing date twice, sometimes not the same: 84 named, 84 stated, 78 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.kommunaljobb.no -->
<!-- script: kommunaljobb.py -->
<!-- countries: NO -->
<!-- terms-read: none-found · https://www.kommunaljobb.no/om-oss/ · 2026-12-10 -->
<!-- content: measured · **`kommunaljobb.py list`, 2026-12-10 08:30:29–08:33:20Z, exit 0: the sitemap names 84 adverts; 84 opened, 0 unread; 78 emitted, 6 past their closing date and set aside; 9 adverts whose two closing dates differ, both in the record.** Nulls on the 78: `place` 21 (the advert gives the county alone), no other field · 2026-12-10 -->
<!-- witness: the list's own «84 ledige stillinger funnet», equal to the sitemap's 84 · 2026-12-10 -->

**What it is:** a board where Norwegian municipalities, counties and their companies publish their own
vacancies.

**The rules:** the group `*` refuses `/files/files/`, `/download/` and `/application-redirect/`. The sitemap,
`/jobs/` and `/job/…` are open. We present ourselves as Claude-User. 2 s between requests.

**The route:** the declared sitemap names every advert. The list shows 20 and its «Vis mer» button has no
address, so it is read once, for its total. Each advert is opened once for its `JobPosting`: 86 requests,
about three minutes.

**The closing date is written twice.** «Søknadsfrist» is typed by the employer; `validThrough` is the
platform's and falls on the day after the last one, at any hour («2027-01-04T14:41:21» for «03.01.2027»).
Read that way they agree on 68 of the 84 adverts; on 7 more the typed field is a word («Snarast»,
«Løpende») or no date at all («20.12.20262»), and `validThrough` stands alone. On 9 they differ: four typed a year too early («17.01.2026» for
an advert posted on 2026-12-09), five by one day to a month. The record then carries both, `deadline_conflict`
is true, the run names the advert, and **the later of the two is `closes`**. An advert past it is counted,
never emitted.

**The record:** id, title, URL, employer, town, county, categories, the day it was posted, `closes`, and the two
dates as the site wrote them. The advert's text is never emitted: it ends with contact persons and their
telephones.

**Not established:** which of the two dates the employer holds to when they differ.
