# Board adapter — Hipo.ro (`www.hipo.ro`, Romania): shipped as `hipo.py` — **2 009 adverts stated; the unfiltered list gives 1 940 of them because its pages overlap, and `--full` finds the rest on the trade lists: 2 008**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hipo.ro -->
<!-- script: hipo.py -->
<!-- countries: RO -->
<!-- terms-read: personal-use · https://www.hipo.ro/locuri-de-munca/termeni · 2026-12-10 -->
<!-- content: measured · **`hipo.py list` (default), 2026-12-10 07:50:47–07:52:28Z, exit 0: 51 pages, the whole pager; 1 946 distinct adverts, 1 940 emitted, 6 adverts of the site's own survey set aside, 0 older than 60 days, 56 repeats, 0 unread.** **`--full`, 07:59:51–08:05:16Z, exit 0: 40 trade lists more, 111 pages, 68 adverts the main list had skipped; 2 014 distinct, 2 008 emitted** · 2026-12-10 -->
<!-- witness: the list's own total, «2009 Joburi», the same on the 51 pages · 2026-12-10 -->

**The rules:** `User-agent: *` refuses `/public/prvfiles/`, `/objects/` and `/angajator/`. The lists and the
adverts are open. We present ourselves as Claude-User. 2 s between requests.

**The route:** the home page links `/locuri-de-munca/cautajob`, which has no filter. It shows 40 adverts a page,
states its total and writes its pager; the adapter follows only the link marked `page-next`. A default run is 51
requests.

**The list skips some of its own adverts.** Eight pages begin with the seven adverts that ended the page before,
and the last page is seven short. Three walks over six minutes gave the same 1 946 adverts. The missing ones are
real: the trade lists hold 68 adverts the main list does not show. `--full` reads every trade list the home page
links, without its `utm_*` parameters: 163 requests in all, five and a half minutes. It ends five adverts above the
stated total, unexplained.

**The date is the last update** («Actualizat la» on the advert), not the publication: 1 715 of the 2 008 carried
the day's date, some under very old ids. No advert writes a closing date, on the list or on the five pages opened.
So `closes` is always null, and an advert not updated for more than `--max-age` days (60 by default, strict) is
counted, never emitted.

**Traps:**
- The place can be «Hybrid» or «Remote» **instead of** the town. It goes to `work_mode` and `place` is null (445
  of 2 008). The town is then on the advert's page, which is not opened.
- «Strainatate» means abroad: no `country` on those 5.
- «Top Jobs Romania», «Hipo Job Finder» and «Entry Level Jobs in TOP Companies» are Hipo's own collections. The
  real employer is at the end of the title («… - Oracle»); `employer` keeps what the card says.
- «Confidential» gives a null employer and `employer_confidential: true`.
- «Cei Mai Doriti Angajatori» is the site's survey, posted as one advert per town. Set aside.

**The record:** id, URL, title, employer, place, work mode, salary as shown (114 of 2 008), last update. The
advert's text is never emitted.

**Never:** the candidate pages (`contNouCandidat`, `logincontcandidat`), the application form, a CV page.

**Not established:** why the pages overlap by seven.
