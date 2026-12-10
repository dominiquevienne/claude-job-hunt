# Board adapter — NepalYP Jobs (`www.nepalyp.com`, Nepal): shipped as `nepalyp.py` — **`/jobs/all` and its `rel="next"` pages, 40 adverts = «We found 40 job offers», every one posted by one account, «Kantipurjob.com»; 10 emitted, 30 older than 60 days set aside, since no close date is written**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.nepalyp.com -->
<!-- script: nepalyp.py -->
<!-- countries: NP -->
<!-- content: measured · **`nepalyp.py list`, 2026-12-09 21:13:42–21:13:45Z, exit 0: 2 pages by rel="next", 0 unread; 40 distinct, 0 repeated, 0 unread cards; 30 set aside as older than 60 days; by poster account, all read: Kantipurjob.com 40 (1 account); 10 emitted, the page states «We found 40 job offers».** Earlier measurement (#2019, ab): `/jobs` 200, 21 206 B, 17:37:16Z; `/jobs/all` 200, 36 651 B, 17:38:08Z; Claude-User, no challenge · 2026-12-09 -->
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

The board writes no close date, in the list or (per ab) in the `JobPosting`. So **only adverts at most
60 days old are emitted by default**; `--max-age N` widens the cut. The older are set aside and counted,
and the run line names the cut. «N month(s) ago» counts as its maximal age, 30N+29 days, so «1 month» is
emitted and «2 months» is not (the rule `punajuaj.py` applies). On 2026-12-09, 30 of the 40 were set aside,
the oldest from 2026-06-13. An advert with no readable age is emitted and counted.
