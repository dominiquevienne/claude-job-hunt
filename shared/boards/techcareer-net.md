# Board adapter — Techcareer.net (`www.techcareer.net`, Turkey): shipped as `techcareer.py` — **117 adverts stated and read, 112 emitted; the other 5 stand on the open list with a closing date of February or March 2026**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.techcareer.net -->
<!-- script: techcareer.py -->
<!-- countries: TR -->
<!-- terms-read: no-clause · https://www.techcareer.net/hizmet-sozlesmesi · 2026-12-10 -->
<!-- content: measured · **`techcareer.py list`, 2026-12-10 13:33:17–13:37:23Z, exit 0: 6 pages of the 6 stated, 117 adverts, 0 repeats, 112 emitted, 5 closed by their own date, 13 with a hidden employer, 0 internships.** Earlier measurement: 116 stated at 07:21:59Z · 2026-12-10 -->
<!-- witness: the site's own count, 117, equal to the adverts read over its 6 pages · 2026-12-10 -->

**What it is:** a Turkish IT board of the Kariyer.net group. Digital marketing and product roles stand
beside the IT ones.

**The rules:** `*` forbids `*/clkn/*`, `*/clkg/*` and `*?lpt=*`, none of which is asked, and writes no
`Crawl-delay` (read 2026-12-10 13:14Z). Our pace is 2 s.

**The terms:** `https://www.techcareer.net/hizmet-sozlesmesi`, «KATILIMCI HİZMET SÖZLEŞMESİ», read whole
on 2026-12-10 at 13:14:42 UTC, per `shared/reading-terms.md`. It is a membership agreement: nothing on
automated access, on copying adverts, or on giving content to an AI model.

**The route:** `/jobs`, then the addresses the page's own pager links,
`/jobs?jobs[isCompleted]=false&jobs[page]=N&searchIdIsFiltered=false`. The adverts are in each page's own
`__NEXT_DATA__`. Then each advert's page, the only one with its dates. The data addresses
(`/_next/data/…`, the API) are never asked.

**Traps:**
- **A plain `?page=N` is ignored: the site answers 200 with page 1 again.** The page number the data
  states is checked against the one asked, and a mismatch is an unread page (exit 6).
- **The open list keeps adverts whose closing date is long past**: the 5 not emitted, all on the last
  page, closed between 2026-02-05 and 2026-03-14. The site marks none of them completed.
- Dates are read as days in Turkey (UTC+3).

**The record:** an employer the site hides is None with `employer_hidden: true`; 13 of 112 on
2026-12-10, and `employer_note` carries the site's words («Gizli Firma») for 11 of them. `internship`
comes from the site's own work type («Stajyer»); no advert had it. `country` is set only when the place
ends in a country known here. No field was empty on more than 12 % of the rows, but `other_places` and
`employer_note`, which are for the exception.

**Not carried:** the description, and the application form.

**What can still slip through:** an internship the employer did not file as one. `posted` is the start
day of the advert, which a renewal can move.

**Never:** an account, a CV or a job-seeker section, a contact.
