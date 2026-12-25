# Board adapter — Loker.id (`www.loker.id`, Indonesia): a national job board — **`loker_id.py list --from`: the list pages the user's own browser saved, 21 jobs a page; 12 945 stated on 2026-12-24** (#2228)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.loker.id -->
<!-- script: loker_id.py -->
<!-- countries: ID -->
<!-- terms-read: personal-use · https://www.loker.id/disclaimer · 2026-12-10 -->
<!-- content: measured · **the `/cari-lowongan-kerja` page saved by the owner from their own browser, 2026-12-24 (173 129 B): `loker_id.py list --from` read 21 of its 21 cards, 21 distinct, the contract filled on 21/21 (pay bounds on 11, 10 with no pay printed), all 21 «Prioritas»; the page states 12 945; page 1 read, no walk yet — its pager links `/page/2`, to page 617** · 2026-12-24 -->
<!-- witness: the count above the list («12.945 lowongan»), against the cards read · 2026-12-24 -->
<!-- route: browser · 21 · 2026-12-24 -->

**What it is:** an Indonesian national job board.

## The route

**Our client is answered 403.** `robots.txt` gave 403 on 2026-12-14 (no rules read, `certain: False`, #283), and so did `/disclaimer` on 2026-12-24 (5 511 B, 15:45:00Z). Not retried.

**A real tab reads the list.**
- On 2026-12-10 and again on 2026-12-24, `/cari-lowongan-kerja` showed without a challenge.
- On 2026-12-14 an interstitial («Un instant…») lifted by itself, without a click. The route was withdrawn for that alone; **Q75 (owner, 2026-12-21) has since ruled that a challenge which lifts by itself does not stop us: we read after it.** The route is re-established on 2026-12-24.
- **A check that asks for a box or a click stops the tab.** Nothing is ever clicked for the user.

**What the adapter does:**
- **`loker_id.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.loker.id/cari-lowongan-kerja`; if an interstitial shows, wait for it to lift by itself.
  2. Save the page as «Web page, HTML only».
  3. Run **`loker_id.py list --from <file> […]`**.
- **For more,** the page's own pager links `/cari-lowongan-kerja/page/N`; the run names the next one when it is the page after the current one. Each page opened is saved and given to `--from`.
- **Never asked:** an account, a CV or a job-seeker section, the save and «not interested» controls (both lead to a sign-in), a contact.

## The page and the record

- **The cards** are `<article class="card" data-id="…">`. The title link is `https://www.loker.id/<field>/<sub-field>/<slug>.html`, and the card's overlay link repeats it: the two must agree, or the card does not count (exit 6).
- **The record:**
  - id (`data-id`), address, title, employer;
  - the place as printed («Jakarta Barat», «Remote» → `remote: true`);
  - the badges: «Prioritas» → `promoted`, an optional work mode («Hybrid»), then the contract («Full Time», «Part Time», «Kontrak»), the level and the field. **The place's own suffix repeats the contract** («Jakarta Barat · Full Time»): the two must agree, or the card does not count;
  - the pay as printed, with its bounds in IDR: «Rp 5.7 - 7 Juta» → 5 700 000–7 000 000 (the point is a decimal, a juta a million); a single figure («Rp 7 Juta») is both bounds. Any other form keeps the text and no bounds. 10 of 21 cards print no pay;
  - `posted_local`, the `datetime` as printed (`2026-12-24T16:31:52`), **with no zone: the page prints none, so none is assumed**; `posted_ago` («5 jam yang lalu»); `new` for «Baru».
- **The count:** «12.945 lowongan» above the list, set against the cards read. One page holds 21; the pager goes to page 617 (617 × 21 = 12 957 slots).
- **Not established:** the list's order. Every card read on 2026-12-14 (42) and on 2026-12-24 (21) is «Prioritas», so the list is not shown to run newest first.
- **Expired and non-job notices: not marked by the source** (the pilot's ruling of 2026-12-25 on #2228). `https://www.loker.id/cari-lowongan-kerja`, read on 2026-12-24 (the owner's saved page) and 2026-12-14 (a tab): every card is «Prioritas», with no closing date and no notice type. So nothing is counted apart, and the run says «expired and non-job notices: not marked by the source», never «0». Opening each advert for its `datePosted` would be a separate improvement.

## The terms

Read on 2026-12-10 at 18:30Z: «Tidak diperkenankan mereproduksi, memodifikasi, menyalin atau mendistribusikan atau menggunakan untuk tujuan komersial setiap materi atau Konten LokerID». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**Page 2 and the dates**, a tab, 2026-12-10 at 19:18Z, no challenge shown: `/cari-lowongan-kerja` and `/cari-lowongan-kerja/page/2` each show 21 adverts. A card gives the employer, the post, the town, the contract, the pay when stated and a relative posting date («6 hari yang lalu»); no closing date and no total are shown.

**Before 2026-12-10** the board was in no card and no issue.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe (2026-12-10).** Open `/cari-lowongan-kerja` from the home page's menu, read the cards, follow «Next».

**Traps:**
- **A challenge may show one day: then stop, click nothing.**
- On 2026-12-10, page 2 was not opened and no date was read. Since 2026-12-24 each card's `datetime` is read.

## The second tab: an interstitial, and the route lapses

**Read by `code` in a real tab on 2026-12-14, 01:42:28–01:43:17Z, for #2228, navigation only.** `robots.txt` answered 403 to our client at 01:42Z, so no rules were read (`certain` false).

- **The home page first showed «Un instant…», an interstitial, which lifted by itself.** Nothing was clicked and no box was shown. Under Q40 a challenge the tab shows is a stop, even one that resolves on its own (as with #1107 Option Carrière and 108.jobs). **The browser route is therefore not established on 2026-12-14.**
- What was seen before stopping: `/cari-lowongan-kerja` and `/cari-lowongan-kerja/page/2` held 21 cards each, **all 42 marked «Prioritas»** (promoted adverts), with a pager to page 600. **The cards no longer carry any date**, relative or absolute.
- One advert, opened from the list's own link, carries a JobPosting whose `datePosted` is absolute (`2026-12-07T13:58:06+07:00`). No `validThrough` was seen.
- **For a later reading:** a route bounded at 30 days would have to open each advert for its date, and with every card promoted, the list is not shown to run newest first.

**This host is not read again in this pass**, and it is not declared closed.

**Ticket:** #2228 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
