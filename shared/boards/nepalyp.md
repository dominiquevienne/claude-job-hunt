# Board adapter — NepalYP Jobs (`www.nepalyp.com`, Nepal): shipped as `nepalyp.py` — **`/jobs/all` and its `rel="next"` pages, 40 emitted = «We found 40 job offers»; every one posted by one account, «Kantipurjob.com»; 30 of 40 a month old or more, and no close date is written**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.nepalyp.com -->
<!-- script: nepalyp.py -->
<!-- countries: NP -->
<!-- content: measured · **`nepalyp.py list`, 2026-12-09 21:09Z (run line read at 21:09:05Z), exit 0: 2 pages by rel="next", 0 unread; 40 distinct, 0 repeated, 0 unread cards; 30 shown as posted a month or more ago; by poster account: Kantipurjob.com 40 (1 account); 40 emitted, the page states «We found 40 job offers».** `posted` 2026-06-13 → 2026-12-04, null on 12 («N month(s) ago»). Earlier measurement (#2019, ab): `/jobs` 200, 21 206 B, 17:37:16Z; `/jobs/all` 200, 36 651 B, 17:38:08Z; Claude-User, no challenge · 2026-12-09 -->
<!-- witness: the board's own «We found 40 job offers» — equal · 2026-12-09 -->

**What it is:** the jobs board of Nepal Yellow Pages, a business directory.

**The rules:** both tokens fall under `*`, which allows `/jobs/all` and the adverts. Never asked:
`/create-business-listing`, `/jobs/post-a-job` and sign-in, all refused in `gate()` before any request.

**The route:** `/jobs` is a front page. Its «Browse all N jobs» button links `/jobs/all`, which states
«We found N job offers», shows 20 cards a page, and writes `rel="next"` to the next page. The walk follows
`rel="next"` until a page writes none. No number is composed.

**The record** comes from the card:
- the title;
- the **poster**, i.e. the «JOB BY» account `/company/<id>/<slug>`;
- the age, the kind and the hours as shown.

**The excerpt is never emitted, and no advert page is opened.** Its application form (CV upload) is never
touched, and its Cloudflare-obfuscated e-mails are never decoded.

**One poster account:** on 2026-12-09 all 40 adverts were posted by an account named «Kantipurjob.com».
They are NepalYP adverts posted by that account. Their pages link no kantipurjob host (ab read one), so
**no `same_as`** is written. The run line prints the count per poster account.

**Dates:** the age is shown three ways.
- «5 days ago» and «13 Jun, 2026» give `posted`.
- «3 month(s) ago» is not a day, so `posted` stays null (12 of 40).

The board writes no close date, in the list or (per ab) in the `JobPosting`. So a listed advert is taken
as open and emitted. **30 of the 40 were shown as posted a month or more ago, back to 2026-06-13**, and the
run line counts them.
