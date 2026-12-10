# Board adapter — Simoon CV, Burkina Faso (`simoon-cv.com/emplois/pays/burkina-faso`): a DECLARED SAMPLE, the 200 offers the page serves of the 1304 it states; adapter `simooncv.py --pays burkina-faso` (#1988)

<!-- verified: 2026-12-09 -->

<!-- hosts: simoon-cv.com -->
<!-- script: simooncv.py -->
<!-- countries: BF -->
<!-- terms-read: no-clause · https://simoon-cv.com/legal · 2026-12-10 -->
<!-- content: measured · **200 served of 1304 stated** — `simooncv.py jobs --pays burkina-faso`, 2026-12-09 16:02:20–16:02:38Z, exit 0: 200 distinct, 200 emitted, 0 unreadable, 0 without a date; Ouagadougou 130, AFRIQUE, Burkina Faso 26. A DECLARED SAMPLE: the other 1104 are behind `Disallow: /api/`, never asked, and which 200 is not established · 2026-12-09 -->
<!-- witness: the page's own «1304 offres en ligne actuellement» (`totalOffres`), against the 200 it serves · 2026-12-09 -->

**The same adapter and the same limits as Niger (#1571) and Congo-Brazzaville (#1804).** The
page comes from search results (ab, #1988), and was not composed. The guard was taken on the exact
path: `*` group, token `claude-user`, no challenge. The adapter writes a country code only for a
slug exercised live (`burkina-faso` → BF) and `null` for any other.
