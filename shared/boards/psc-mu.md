# Board adapter — Public Service Commission (`psc.govmu.org`, Mauritius): shipped as `psc_mu.py` — **public-service notices, open by their closing date and never by «OPEN»; the home page tells which are for serving officers only — 16 open, 175 closed, 191 read**

<!-- verified: 2026-12-10 -->

<!-- hosts: psc.govmu.org -->
<!-- script: psc_mu.py -->
<!-- countries: MU -->
<!-- terms-read: no-clause · https://psc.govmu.org/psc/wp-content/uploads/Disclaimer-note-final.docx.pdf · 2026-12-10 -->
<!-- content: measured · **`psc_mu.py list`, 2026-12-10 07:33:51–07:34:43Z, exit 0, 13 requests: the status list holds 188 lines, the home page 16 notices, 3 of them not in the list; 16 open emitted + 175 closed = 191 read; 6 of the closed still say «OPEN»; 10 for the public, 6 for serving officers only; 0 page unread** · 2026-12-10 -->
<!-- witness: none — the site states no total; the lines of the status list are counted, and each one is emitted, closed or named as unread · 2026-12-10 -->

**What it is:** the Public Service Commission and Disciplined Forces Service Commission of Mauritius. It
publishes the notices for posts in ministries, departments and the Rodrigues Regional Assembly.

**The rules:** `robots.txt` answers with the site's own home page (same md5, 2026-12-10 07:28Z), so no rule
can be read: allowed, not certain. We present ourselves as Claude-User. 2 s between requests.

**The route: two pages, because neither is the whole board.**
- «Advertisement Status» (`/psc/?page_id=28`) lists every notice of the year in the served HTML: issue date,
  post, ministry, closing date, status, and the link of the notice (PDF). It does not say who may apply.
- The home page (`/psc/`) lists the current notices under four headings: «Public Advertisements» and «For
  Serving Officers Only», each «Online» and «Manual Application». On 2026-12-10 it had three notices the
  status list did not have: Director, Health Services; Graphic Artist; Assistant Curator of Vacant Estates.

**The PDF joins them, never the title.** Two notices «Registration Officer / Senior Registration Officer»
have the same dates: 2026_06420 is for the public, 2026_06429 for serving officers only. A «Manual» notice
links a page of the site, which is opened once to read which PDF it shows. `serving_officers_only` is true,
false, or null when the home page does not list the notice.

**The date decides.** «OPEN» outlives the closing date: 6 of the 19 lines marked so had closed. A notice is
open on its closing day, Mauritius time. The hour the home page adds, usually 15:00, stays in
`closes_as_shown`; on the last day it has to be read.

**Repeated lines are kept.** Six pairs share post, ministry and dates; each line has its own PDF. The reverse
exists too: one PDF (2026_00870) serves several specialist posts, so the post's title joins the ledger id there.

**The record:** post, ministry, issue and closing dates, status as written, the notice's PDF as an address,
its page when it has one, the heading it stands under. The PDF is not opened: the user reads it to apply.

**Never:** the online application (a MauPass sign-in), results, names of candidates, the officer who
published a page.

**Not established:** what the status list shows in January. Its title names one year; if it starts again
empty, the home page still gives the current notices and the run says that the list did not read.
