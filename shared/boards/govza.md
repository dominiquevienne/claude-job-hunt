# Board adapter — South African Government, «Government jobs this week» (`www.gov.za`, South Africa): the DPSA's weekly Public Service Vacancy Circular — **1122 open posts emitted from Circular No. 44 of 4 December 2026 (297 national, 825 provincial)**; adapter `govza.py` (#2600)

<!-- verified: 2026-12-20 -->

<!-- hosts: www.gov.za -->
<!-- script: govza.py -->
<!-- countries: ZA -->
<!-- terms-read: personal-use · https://www.gov.za/terms-and-conditions-use-0 · 2026-12-20 -->
<!-- content: measured · **`govza.py jobs`, 2026-12-20 15:19:42–15:19:57Z, exit 0: Circular No. 44 of 4 December 2026, the one `/government-jobs-week` links; National 213 pages of text, 297 posts read, 297 open; Provincial 477 pages, 828 posts read, 825 open — 1122 emitted, 3 post numbers read twice, 0 unreadable, 0 past their closing day (the earliest closing date is 2026-12-21).** The circular states no total · 2026-12-20 -->
<!-- witness: none — neither the page nor the circular states a count; `govza.py jobs` prints the circular, the pages and the posts per part · 2026-12-20 -->
<!-- route: http · 1122 · 2026-12-20 -->

**What it is:** the South African Government portal publishes, under «Government jobs this week», the
Department of Public Service and Administration's **Public Service Vacancy Circular**: the vacant posts of the
national departments and the nine provinces, one circular a week. A search named the page on 2026-12-20.
Issue #2600.

**The rules** (`robots.txt`, 200, 2 062 B, 2026-12-20 14:43:40Z): `*` refuses `/media/oembed` and the per-language
`search?` pages; `/government-jobs-week` and `/sites/default/files/` are open.

**The terms** (`/terms-and-conditions-use-0`, linked by `/`, read 2026-12-20 14:43:48Z): users «may view, copy,
download to a local drive, print and distribute the content of this website … only for non-commercial
informational or reference purposes». No clause on automated access. Class: `personal-use`.

## The route

`/government-jobs-week` links the complete circular («Public Service Vacancy Circular No. 44 of 4 December 2026»),
the Z83 application form, and the circular's two parts: «Download PDF of National Government jobs»
(`/sites/default/files/2026-12/National.pdf`, 1 711 510 B) and «… Provincial Government jobs» (`Province.pdf`,
3 637 846 B). **The adapter reads the two parts and never the complete file**, which repeats them. No address is
composed: the week's addresses come from the page.

The parts are PDF-1.6 files that end their lines with a lone CR. The shared reader (`employmentgovsc.py`) read
them as 0 pages until #2604 taught it that form. They are read in memory and never written to disk.

## The record

Each post is `POST 44/NN : <TITLE> REF NO: <ref>` under its annexure, which opens with the department in capitals
(a provincial one as «PROVINCIAL ADMINISTRATION: <PROVINCE>» then «DEPARTMENT OF …») and a `CLOSING DATE`. A
provincial annexure holds several departments, each under its own heading, and the adapter follows them. The record
carries the post number, title, reference (null for 365 of 1125 posts, which write none on the post's own line),
department (`employer`), province (null for a national department), centre, salary as written, closing date as an
ISO date, the circular's number and date, and the part's address. The ledger id is `govza:psvc-<circular>:<post>`.

**Never emitted:** `ENQUIRIES` names an officer and a telephone number, and `APPLICATIONS` a postal address or an
e-mail. Both stay in the document, and each record names what it left in `withheld_fields` (`contact_details`,
`postal_address`). An e-mail or a number found in the title or the centre is replaced and named. A salary is
not scrubbed for numbers, because its figures are amounts.

**What the layout does not settle:** the department is read from the headings. Where a provincial annexure
changes department without a heading the reader recognises (one beginning «DEPARTMENT OF» or «OFFICE OF THE»),
the posts keep the previous one. Three post numbers occur twice in the Provincial part; the first is kept.

## December

The page says the circular «is published on a weekly basis (except for December)». A run on 2026-12-20 still reads
No. 44 of 4 December 2026, whose posts close from 21 December 2026 to January 2027, and the run line names the
circular and its date. A week with no new circular is the board's own state, not a failure.
