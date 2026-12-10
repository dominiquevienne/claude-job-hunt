# Board adapter — sozjobs.ch (`www.sozjobs.ch`, Switzerland): social and health-care jobs — **1 079 adverts in its sitemap, 100 s between requests; a run is a sample of five**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.sozjobs.ch -->
<!-- script: sozjobs_ch.py -->
<!-- countries: CH -->
<!-- terms-read: no-clause · https://www.sozjobs.ch/agb · 2026-12-10 -->
<!-- content: measured · **`sozjobs_ch.py list --query sozialpaedagog`, 2026-12-10 13:33 UTC, exit 0: 1 079 adverts in the sitemap, 131 whose address carries the word, 5 opened, 5 emitted** · 2026-12-10 -->
<!-- witness: the sitemap's 1 079 at 13:23 UTC; the site states no overall total in the HTML read · 2026-12-10 -->

**What it is:** A Swiss board for social work and care, in no card and no issue before. **Its rules ask for 100 s between requests.** Issue #2200.

**The route.** `jobOffer.xml`, declared by `robots.txt`, then the `JobPosting` of each advert.

**The host asks for 100 s between two requests, and the adapter waits.** Reading all 1 079 adverts would take more than a day. So a run opens **five**, in about ten minutes, and its run line says how many it left. Give `--query` with the user's words, several times if needed: the sitemap is read once and its addresses carry the titles.

**Overlap with sozialinfo (`sozialinfo.md`), measured 2026-12-10 on the titles:** 157 of the 1 078 adverts have a title that sozialinfo also lists, out of its 720 adverts read. Many of those titles are generic; 66 have four words or more. So at most about one advert in seven is on both, and the two boards are worth sweeping together. The employers were not compared, since that costs a page per advert.

**Dates.** The advert states its posting and closing dates; the closing date decides. **Never emitted:** the street, the text.

**A raw tag in an advert's text.** On 2026-12-10 two adverts of five did not parse. The one examined, J1001867, held a raw `<script>` tag in its text, which cut the `JobPosting`. The adapter empties that text and reads the rest.

**What the terms say.** Read on 2026-12-10 at `www.sozjobs.ch/agb`: nothing about robots, and nothing about copying.
