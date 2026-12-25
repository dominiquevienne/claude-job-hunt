# Board adapter — Sajjil (`sajjil.gov.jo`, Jordan): the Ministry of Labour's national employment platform — shipped as `sajjil.py`: 1 446 opportunities over the 290 pages its pager names

<!-- verified: 2026-12-08 -->

<!-- hosts: sajjil.gov.jo -->
<!-- script: sajjil.py -->
<!-- countries: JO -->
<!-- terms-read: unreadable · https://sajjil.gov.jo/ · 2026-12-16 -->
<!-- route: none · withdrawn until its terms are read — owner, Q96, 2026-12-24 · 2026-12-24 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1790): `sajjil.py jobs` at 16:38:32–16:49:49Z read 290 of the 290 pages its pager names, 5 opportunities a page: 1 446 distinct, 1 446 emitted, 0 unreadable**; 1 179 employment, 267 training leading to employment. The list states no total; 7 deadlines sampled across it (pages 1 to 290) were all on or after 2026-12-08 · 2026-12-08 -->
<!-- witness: the last page the pager names (290 on 2026-12-08) × 5 a page; no stated total exists · 2026-12-08 -->

**What the platform is:** Sajjil is the national electronic employment platform of
Jordan's Ministry of Labour. Its host is cited verbatim in the ministry's announcements.

**The rules (2026-12-08):** `User-agent: *` and an empty `Disallow:`. Nothing is refused, and
there is no `Crawl-delay`, so 2 s are ours.

**The route:** `/opportunities?page=N`, rendered server-side, newest first: ids 57904–57908
on page 1, 50921 on page 290. From each item the adapter reads:
- the sector, the job title and the opportunity type;
- the employer: the link text in `div.pic`, with the hidden programme badge removed. 676
  items have no badge, and the badge's label is not the employer;
- the city: empty on the board for 59, written `null`;
- a one-line summary, counted and never copied.

**Open or not:** the list shows no dates; each advert page (`/opportunities/N/info`) states
its publication date and its deadline.
- 7 deadlines sampled across the whole list were all on or after the day of measurement, so
  the list behaves as the open set. That is measured on 7, not proven.
- `--details` reads every advert page (about 50 minutes) and never emits an advert past its
  deadline. It counts the expired ones, so each detailed run re-measures that basis.

## Withdrawn — owner, Q96, 2026-12-24

**This board is no longer offered, and its script refuses to run** (`WITHDRAWN` in `skills/job-scan/scripts/sajjil.py`,
exit 9, no request). No key in `config.yml` reopens it, `terms_acknowledged` included. The owner's rule (#2273):
terms searched for and not found may ship; terms that exist and could not be read are withdrawn until they are read.

Why: its terms were never read: no answer to our client on 2026-12-15 (asked twice), and the tab did not finish loading on 2026-12-16.

**What would bring it back:** its terms read in full, filed on this card as `terms-read:` with any result other than
`unreadable`, and then the withdrawal removed from the script in a PR that says so. The code stays as it was.
