# Board adapter — Ajira (`www.ajira.go.tz`, Tanzania, #1880): the Public Service Recruitment Secretariat's vacancy notices — an archive API listing PDFs, each open until the deadline it states — shipped as `ajira.py`

<!-- verified: 2026-12-09 -->

<!-- hosts: www.ajira.go.tz -->
<!-- script: ajira.py -->
<!-- countries: TZ -->
<!-- terms-read: none-found · https://www.ajira.go.tz/ · 2026-12-10 -->
<!-- content: measured · **live run 06:58:35–06:59:28Z: 4 notices emitted, open by their own deadline** — 24 published since 2026-10-10 read on 3 archive pages of «1566»; 18 past their deadline; 1 with no deadline we could read (a relative one, «two weeks from the date of advertisement»), 1 PDF with no text layer, both named · 2026-12-09 -->
<!-- witness: the archive's `total_items` (1 566 on 2026-12-09), stated beside the notices read in the window · 2026-12-09 -->

**The rules (2026-12-09):** `/robots.txt` answers 200 with the application's HTML (1 889
bytes), not a rules file. `allowed()` reads an absence of rules (`certain: False`, #283). No
`Crawl-delay`: our 2 s.

**The site changed** since the Tanzania page's survey (32 PDFs linked from the home page). It is
now a Nuxt application («PO-PSRS»). Its `/archive` page calls
`GET /api/v1/archive?page=N&limit=10&category=vacancies`, read in its chunk with `limit` 10 as the
page sets it. **The client sends `Authorization` only when someone is signed in**: an anonymous
call carries no header from the bundle, and neither does ours.

**The notice is a PDF**, at `/api/v1/vacancies/attachment/token/<download_token>/download`, the
address the page builds. The token is stable: the same token served the same file at
06:52Z and 06:59Z. Text is read with `employmentgovsc`'s ToUnicode reader.

**Open = the deadline the notice states**, today or later in Tanzania (EAT, UTC+3 all year). On
the 50 newest notices (2026-12-09):
- 47 state one readable date, in four forms: «Mwisho wa kutuma maombi ya kazi ni tarehe 18
  Desemba, 2026», «… tarehe 20/09/2026», «Deadline for application is 14th December, 2026», and
  runs split mid-word («nitarehe26 Novemb a,202 6»). The date is read after the cue with every
  space removed.
- 2 PDFs have no text layer; 1 gives a relative deadline. **Both kinds are named in the output
  and never emitted as open.**

**How far back:** publication to deadline was 7 to 17 days on those 47 notices, 13 in most. The
walk stops at the first notice published more than **60 days** before today, and does not fetch
it. One run is about 3 archive pages and 25 PDFs, under a minute.

**The unit is the notice** («TANGAZO LA NAFASI ZA KAZI <employer>»). A notice can list several
positions; they are not split. Volunteer («KUJITOLEA») and transfer («KUHAMIA») notices are
notices too, and their title says which.

**Contacts:** the record carries the notice's title, its employer (the title's rest), its
publication date and its deadline. **No text of the notice body** is carried, so its addresses,
e-mails and telephones never are. Title and employer still pass the shared scrub, with a marker
declared (#1321).

**Not used:** JobWeb Tanzania (`www.jobwebtanzania.com`, `Crawl-delay: 30`). Its job feed's
`lastBuildDate` is 20 Nov 2026 and its newest advert closed on 28 Nov: dormant on 2026-12-09
(#1880).
