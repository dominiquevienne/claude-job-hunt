# Board adapter — Sri Lanka Gazette, «Posts - Vacant» (`documents.gov.lk`, Sri Lanka): the public service's vacancy notices, Part I Section II (A), each Friday — **4 notices read on 2026-12-21 in the 2 newest issues with their English section, 1 still open**

<!-- verified: 2026-12-21 -->

<!-- hosts: documents.gov.lk -->
<!-- script: gazette_lk.py -->
<!-- countries: LK -->
<!-- terms-read: none-found · https://documents.gov.lk/home · 2026-12-21 -->
<!-- content: measured · **`gazette_lk.py list`, 2026-12-21 04:50:51–04:51:06Z, exit 0: of the 4 newest issues, 18.12 and 11.12 had no English Section II (A) online; 04.12 and 27.11 gave 4 notices, 3 past their closing date, 1 emitted (Sri Lanka Army, officer cadets, no closing date read)** · 2026-12-21 -->
<!-- witness: none — an issue states no count of its notices · 2026-12-21 -->

**What it is:** the Gazette of the Democratic Socialist Republic of Sri Lanka, published each Friday by the Department of Government Printing. Part I, Section II (A) opens with «Posts - Vacant»: the vacancy notices of ministries, departments and the forces. Recruitment examinations follow, in a section of their own. Added by issue #2654, during the pilot's national pass of 2026-12-21.

**Rules** (2026-12-21): `https://documents.gov.lk/robots.txt` answers 404, so no rules, certain. `www.documents.gov.lk` failed at TLS and is not used. No `Crawl-delay`.

**Terms:** none found. In a tab, the menu, the footer and the root link no terms, privacy or disclaimer page; the footer says only «© 2025 All Right Reserved».

## The adapter

- **Three steps**, all on this host:
  1. `/web/gazettes` carries the ten newest issue dates in its page (`"initialData":{"dates":[…]}`).
  2. `/web/Gazette?date=YYYY-MM-DD` carries the issue's files (`partContentArray`). The adapter takes Part 1, section 2, ENGLISH, PDF.
  3. `/api/content-file-proxy?file=/gazette-content/…` serves that PDF. This is the address a tab shows behind the «E» button, read on 2026-12-21.
- **An issue whose English section is not online** is named and passed over. On 2026-12-21 that was the case for the two newest issues, 18.12 and 11.12.
- **The PDF is read in memory** with the shared reader (`employmentgovsc`), each page cut at its middle into the left column, then the right one. On 2026-12-21 the reader was corrected to apply the text matrix's scale: this Gazette sets ten-point text with `10 0 0 10 x y Tm`.
- **A notice** is what stands between the section's own «Posts – Vacant» heading (the last one; the cover's index names it too) and «Examinations, Results of Examinations»:
  - a heading in capitals (the ministry or department), which becomes the employer;
  - then the post's title, up to the first paragraph.
- **The closing date** is the first «on or before DD.MM.YYYY» or «closing date … DD.MM.YYYY». A notice past it (Colombo time) is set aside. One without a readable closing date is kept, dated by its issue.
- **The address** of a row is its issue's PDF.

**Tests:** `tests/test_gazette_lk.py`, on PDFs built by the test around invented notices; no real issue is kept in the repository.
