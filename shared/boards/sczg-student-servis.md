# Board adapter — Student servis, Sveučilište u Zagrebu (`www.sczg.unizg.hr`, Croatia): shipped as `sczg.py` — **student jobs of the University of Zagreb's student centre, the whole public list in five requests**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.sczg.unizg.hr -->
<!-- script: sczg.py -->
<!-- countries: HR -->
<!-- terms-read: no-clause · https://www.sczg.unizg.hr/wp-content/uploads/2026/04/Opci-uvjeti-poslovanja-23042026.pdf · 2026-12-10 -->
<!-- content: measured · **`sczg.py list`, 2026-12-10 20:26:16–20:26:25Z, exit 0: 461 adverts stated, 461 distinct read over 5 pages, 377 emitted; 83 past their last day, 1 undated and older than 60 days, 0 unreadable** · 2026-12-10 -->
<!-- witness: the list's own total, `X-WP-Total: 461`, equal to the distinct adverts read · 2026-12-10 -->

**What it is:** the student employment service of the University of Zagreb. **These jobs go through a student's contract
with the centre**: every row says `contract: student`.

**The rules:** the host has no `robots.txt` (404). We present ourselves as Claude-User, 2 s between requests.

**The terms:** the «Opći uvjeti poslovanja» of 23 April 2026 (PDF, read on 2026-12-10) govern the students' contracts.
No clause on reading the site.

**The route:** the page `/poslovi` carries its first 30 adverts as data, and each names the list it comes from,
`/wp-json/wp/v2/jobs`: WordPress's public list, with no key and no special header. It is asked for 100 adverts at a time.

**The contacts are never sent to us.** That list also holds the employer's contact, the centre's contact and the text of
the advert. The request names the fields it wants (`_fields`), and those are not among them. A telephone or an e-mail
typed in a free field (place, pay, hours) is blanked; none was met on 2026-12-10.

**The dates:** `active_until` is the last day. **The list keeps adverts past it**: 83 of 461 on the day of the measure.
They are counted and left out.

**What to know of the row:** `place` and `pay` are what the employer typed, not parsed. An address often names no town
(«Ulica Velimira Škorpika 11»), and the pay can announce two years at once. `--category` and `--word` filter what is
emitted, not what is read.

**Never emitted:** the text, the contacts, anything from an account.
