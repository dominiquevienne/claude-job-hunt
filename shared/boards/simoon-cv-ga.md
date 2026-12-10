# Board adapter — Simoon CV, Gabon (`simoon-cv.com/emplois/pays/gabon`): a DECLARED SAMPLE, the 200 offers the page serves of the 1056 it states; adapter `simooncv.py --pays gabon` (#1984)

<!-- verified: 2026-12-09 -->

<!-- hosts: simoon-cv.com -->
<!-- script: simooncv.py -->
<!-- countries: GA -->
<!-- terms-read: no-clause · https://simoon-cv.com/legal · 2026-12-10 -->
<!-- content: measured · **200 served of 1056 stated** — `simooncv.py jobs --pays gabon`, 2026-12-09 16:02:03–16:02:20Z, exit 0: 200 distinct, 200 emitted, 0 unreadable, 0 without a date; Libreville 143, Akanda 18. A DECLARED SAMPLE: the other 856 are behind `Disallow: /api/`, never asked, and which 200 is not established · 2026-12-09 -->
<!-- witness: the page's own «1056 offres en ligne actuellement» (`totalOffres`), against the 200 it serves · 2026-12-09 -->

**The same adapter and the same limits as Niger (#1571) and Congo-Brazzaville (#1804).** The
page comes from search results (ab, #1984), and was not composed. The guard was taken on the exact
path: `*` group, token `claude-user`, no challenge. The adapter writes a country code only for a
slug exercised live (`gabon` → GA) and `null` for any other.
