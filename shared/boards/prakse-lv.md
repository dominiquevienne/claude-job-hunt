# Board adapter — Prakse.lv (`www.prakse.lv`, Latvia): internships and jobs — shipped as `prakse_lv.py`: `/vacancies/N` as the list writes its next address — **129 emitted against «129 results», equal: 96 internships, 33 jobs, both kept**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.prakse.lv -->
<!-- script: prakse_lv.py -->
<!-- countries: LV -->
<!-- terms-read: no-clause · https://www.prakse.lv/terms-conditions · 2026-12-10 -->
<!-- content: measured · **`prakse_lv.py list`, 2026-12-09 17:00:49–17:01:03Z, exit 0: 7 pages (`/vacancy/list`, then `/vacancies/2…7`; the 7th added no new id), 0 unread, 129 distinct, the list states 129 — equal; 0 past their date; 129 emitted — by the board's own type, Internship 96, Work 33.** Each page holds 25 list cards, then a «Recommended vacancies» block of 10 that is cut off (ab's «33 adverts» counted the distinct ids of both). · 2026-12-09 -->
<!-- witness: the board's own «129» · 2026-12-09 -->

**What it is:** EURES names Prakse.lv as Latvia's board for traineeships and vacancies. The list
mixes internships and jobs. An adapter says which is which by the board's own type.

**The open question:** the HTML shows 33 of 129 entries and no pager. Find the data address the
page's own script uses, and check it against the rules, before any code.

## Shipped 2026-12-09 (#1978): `prakse_lv.py`

**The route.** `/vacancy/list`, then `/vacancies/2, 3, …`: the list writes the address of its
next results itself (`data-href="/vacancies/2"`, checked on page 1). The walk ends when a page
adds no new id. `/js/*` is refused to `*`, so the load-more script is never read, and no header
is borrowed. The «Recommended vacancies» block below the list is cut off and never counted.

**Both types are emitted.** The card writes «Internship» or «Work», and `type` carries it. The
run line counts each.

**The overlap with VisiDarbi, measured on both sides (2026-12-09 ~17:00Z).** VisiDarbi's «Avots»
filter attributes **1 737** adverts to Prakse.lv. Prakse.lv's own list holds **129**. The
aggregator therefore carries far more under this name than the board lists today (#1977).

