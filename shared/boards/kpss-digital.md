# Board adapter — KPSS Digital, Kadro Bulucu (`kpss.digital`, Turkey): shipped as `kpss_digital.py` — **77 public-recruitment notices listed, all 77 reached without its script, 75 emitted with the source each names**

<!-- verified: 2026-12-10 -->

<!-- hosts: kpss.digital -->
<!-- script: kpss_digital.py -->
<!-- countries: TR -->
<!-- terms-read: personal-use · https://kpss.digital/terms-of-use · 2026-12-10 -->
<!-- content: measured · **`kpss_digital.py list`, 2026-12-10 13:33:17–13:35:56Z, exit 0: 4 ready lists, 77 open or upcoming against the 77 the site lists, 75 emitted (66 open, 9 upcoming, 16 765 posts where a number is stated); set aside: 144 closed, 16 cancelled, 2 corrections.** Earlier measurement: 40 notice links in the home page's HTML, 07:22:01Z · 2026-12-10 -->
<!-- witness: the site's own figures, 68 open and 9 upcoming, 77 listed — equal to the 77 read · 2026-12-10 -->

**What it is:** a site preparing for the Turkish civil-service exam, with a finder of public-sector
recruitment notices. Each names its source. The official portal of most of them, `kamuilan.sbb.gov.tr`,
refused us by country (403, 2026-12-10 07:19:47 UTC), which is what this board is for.

**The rules:** `*` allows `/` and forbids `/api/`, `/arsiv/`, the account pages and a few others; a comment
in the file says every AI crawler but Bytespider is allowed. No `Crawl-delay` (read 2026-12-10 13:14Z).
Our pace is 2 s.

**The terms:** `https://kpss.digital/terms-of-use`, dated 26 Kasım 2026, read 2026-12-10 at 13:14:44 UTC
per `shared/reading-terms.md`. Nothing on automated access, nothing on giving content to an AI model. They
restrict what is kept: «İçerikleri kopyalamamak, dağıtmamak veya ticari amaçla kullanmamak», and «Yazılı
izin olmadan bu içeriklerin herhangi bir şekilde çoğaltılması, dağıtılması veya kullanılması yasaktır»
(no copying, distribution or use without written permission). No text of a notice is emitted: only its
facts, its address and its source.

**The route, and why the 40 are not the limit.** `/kadro-bulucu/` carries 40 of the 77 notices and loads
the rest by script. The same page tells a reader without JavaScript where the whole list is («Listenin
tamamı için hazır listelere bak»), and links four ready pages: `memur-alimi`, `sozlesmeli-personel-alimi`,
`isci-alimi`, `akademik-personel-alimi`. Those links are read from that sentence. Together they held
exactly the 77. If the sentence goes away, the run falls back to the 40 and exits 6. Its `/api/` is
forbidden and is not asked.

**The record:** one row per NOTICE, with `posts` as a field. `status` is the site's, «open» or «upcoming».
`aggregated_from` is the host of the source, `source_name` the site's words for it: `kamuilan.sbb.gov.tr`
34, `kariyer.ibb.istanbul` 15, `www.mit.gov.tr` 8, `www.resmigazete.gov.tr` 8, `www.iskur.gov.tr` 7, others 3.
The source address is often a home page, so no `same_as` is written.

**Often empty, as the site leaves them:** `posts` 30 of 75, `education` 21, `places` 12, `closes` 11.

**What can still slip through:**
- A notice of one post family is not always an employer's advert: the central placement «KPSS-2026/2
  merkezi yerleştirme» and the teaching academy's 15 000 places are emitted as the site lists them. **The
  16 765 posts are therefore mostly one notice.**
- A standing call («sürekli özgeçmiş başvurusu», 8 of them from one employer) has no date at all.
- The overlap with any other Turkish adapter was not measured.

**Never:** an account, a CV or a job-seeker section, a contact.
