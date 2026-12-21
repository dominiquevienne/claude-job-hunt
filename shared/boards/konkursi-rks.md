# Board adapter — Konkursi (`konkursi.rks-gov.net`, Kosovo): the civil service's electronic recruitment portal — **64 open competitions read on 2026-12-21, the portal's own count, from 27 institutions**

<!-- verified: 2026-12-21 -->

<!-- hosts: konkursi.rks-gov.net -->
<!-- script: konkursi_rks.py -->
<!-- countries: XK -->
<!-- terms-read: none-found · https://konkursi.rks-gov.net/ · 2026-12-21 -->
<!-- content: measured · **`konkursi_rks.py list`, 2026-12-21 03:29:50–03:35:34Z: 2 POSTs of 50, 64 open procedures of the 64 the portal counts, 0 unreadable, from 27 institutions (municipalities first: Dragash 7, Istog 5); a place stated on 12; posted 2026-11-24 to 2026-12-19, closing 2026-12-22 to 2027-01-17** · 2026-12-21 -->
<!-- witness: the portal's own `count`, 64 open of 6 951 procedures · 2026-12-21 -->

**What it is:** HRMIS («Sistemi Informativ për Menaxhimin e Burimeve Njerëzore»), Kosovo's electronic recruitment portal for the civil service. Ministries, agencies and municipalities publish their competitions there, and Regulation No. 07/2025 on admission to the civil service routes applications through it. The address was attested by an official notice: the Ministry of Defence's PDF «Drejtor i Përgjithshëm në AAPSK» (`md.rks-gov.net`, May 2026), read by `bin/fetch-body.py` at 03:18:20Z, names `https://konkursi.rks-gov.net` four times. Added by issue #2650, during the pilot's national pass of 2026-12-21.

**Rules** (`/robots.txt`, 2026-12-21 03:20:30Z): the address answers 200 with the application's own page (5 067 B, the same md5 as `/`, `c7a98556…`). `_robots` reads it as `unrecognised`, so open and not certain (#283). No `Crawl-delay`.

**Terms:** none found. Neither the application bundle (`main.640fc60b4de03f36.js`) nor the page shown in a tab on 2026-12-21 carries terms, a privacy page or a link to one. The «Ndihma për përdoruesin» menu is a help accordion.

## The adapter

- **The route is the page's own list call**, read in one tab's network log on 2026-12-21 and replayed as a public POST with no token (owner, 2026-12-14, Q60).
  - `POST /api/job/getJobPostings/Al` with a JSON body `{"first", "rows", "items", "sorts"}`.
  - The only filter sent is the one the «Statusi» dropdown sends for «Të hapura»: `Status` = 2, «Open» in the bundle's own enum (Pending 1, Open 2, Closed 3).
  - Only `Accept` and `Content-Type` are sent, as the page sends them. No header is copied from the page.
- **The answer** is `{"data": {"returnObject": {"data": [...], "count": N}}}`. `count` is the portal's own total, so the walk stops once it has read that many, at the page cap (5 pages of 50), or at an empty page.
- **A procedure gives:**
  - its title (`translate.al`);
  - the institution that recruits (`forOrganisation`, else `organisation`);
  - sometimes a place (`workplace`, 12 of 64);
  - one advertisement, with its reference number (`RN…`) and its opening and closing days.
- **The address** is the portal's own details page, `/advertisement/details?refNumber=RN…`.
- **Set aside:** a procedure whose closing day has passed (Kosovo time), whatever its status says.
- **The portal is slow:** about three minutes an answer on 2026-12-21. The timeout is 240 s.
- **Never read:** registration, login, applications, the files.

**Tests:** `tests/test_konkursi_rks.py`, offline.
