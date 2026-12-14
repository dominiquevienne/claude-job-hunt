# Board measurement — Loker.id (`www.loker.id`, Indonesia): a national board — **21 adverts a page, read in a real tab; our client gets a challenge page**

<!-- verified: 2026-12-14 -->

<!-- hosts: www.loker.id -->
<!-- script: none -->
<!-- countries: ID -->
<!-- terms-read: personal-use · https://www.loker.id/disclaimer · 2026-12-10 -->
<!-- content: indeterminate · **a real tab, 01:42 UTC: the home page first showed an interstitial («Un instant…») that lifted on its own; then `/cari-lowongan-kerja` and `/page/2` gave 21 cards each, all 42 marked «Prioritas», none dated** · 2026-12-14 -->
<!-- content: measured · **a real tab, 08:27:31 UTC: `/cari-lowongan-kerja` displays without a challenge and gives 21 adverts, with its own link to `/cari-lowongan-kerja/page/2`. Our client had been answered 403 twice (08:12:20 and 08:12:33 UTC)** · 2026-12-10 -->
<!-- witness: none: no total was read on the page · 2026-12-10 -->
<!-- route: none · not established on 2026-12-14: an interstitial («Un instant…») was served to the tab, a visible challenge under Q40 even though it lifted without a click; the browser route of 2026-12-10 lapses, and nothing is declared closed · 2026-12-14 -->
<!-- route: browser · 21 · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:30Z: «Tidak diperkenankan mereproduksi, memodifikasi, menyalin atau mendistribusikan atau menggunakan untuk tujuan komersial setiap materi atau Konten LokerID». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**Page 2 and the dates**, a tab, 2026-12-10 at 19:18Z, no challenge shown: `/cari-lowongan-kerja` and `/cari-lowongan-kerja/page/2` each show 21 adverts. A card gives the employer, the post, the town, the contract, the pay when stated and a relative posting date («6 hari yang lalu»); no closing date and no total are shown.

**What it is:** An Indonesian board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/cari-lowongan-kerja` from the home page's menu, read the cards, follow «Next».

**Traps:**
- **A challenge may show one day: then stop, click nothing.**
- Page 2 was not opened and no date was read: how old the adverts are is not established.

## The second tab: an interstitial, and the route lapses

**Read by `code` in a real tab on 2026-12-14, 01:42:28–01:43:17Z, for #2228, navigation only.** `robots.txt` answered 403 to our client at 01:42Z, so no rules were read (`certain` false).

- **The home page first showed «Un instant…», an interstitial, which lifted by itself.** Nothing was clicked and no box was shown. Under Q40 a challenge the tab shows is a stop, even one that resolves on its own (as with #1107 Option Carrière and 108.jobs). **The browser route is therefore not established on 2026-12-14.**
- What was seen before stopping: `/cari-lowongan-kerja` and `/cari-lowongan-kerja/page/2` held 21 cards each, **all 42 marked «Prioritas»** (promoted adverts), with a pager to page 600. **The cards no longer carry any date**, relative or absolute.
- One advert, opened from the list's own link, carries a JobPosting whose `datePosted` is absolute (`2026-12-07T13:58:06+07:00`). No `validThrough` was seen.
- **For a later reading:** a route bounded at 30 days would have to open each advert for its date, and with every card promoted, the list is not shown to run newest first.

**This host is not read again in this pass**, and it is not declared closed.

**Ticket:** #2228 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
