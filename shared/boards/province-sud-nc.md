# Board adapter — Province Sud, avis de vacance de poste (`www.province-sud.nc/avpweb`, New Caledonia): the vacancy notices of the province's administration — **34 published notices in one answer on 2026-12-21, all 34 open and emitted**

<!-- verified: 2026-12-21 -->

<!-- hosts: www.province-sud.nc -->
<!-- script: province_sud_nc.py -->
<!-- countries: NC -->
<!-- terms-read: personal-use · https://www.province-sud.nc/mentions-legales/ · 2026-12-21 -->
<!-- content: measured · **`province_sud_nc.py list`, 2026-12-21 02:38:01Z–02:38:04Z, exit 0: one answer of 34 notices, all `PUBLICATION`; 0 closed, 0 that do not read; 34 emitted, closing 2026-12-25 to 2027-01-15** · 2026-12-21 -->
<!-- witness: the length of the endpoint's `data`, every published notice — the page states no total · 2026-12-21 -->

**The Province Sud's own recruitment.** The province, the largest employer of New Caledonia's three provinces, publishes its vacancy notices (AVP) on its own platform. `drhfpnc.py` reads the government of New Caledonia's notices (DRHFPNC), not the provinces'. Added by issue #2640, during the pilot's national pass of 2026-12-21.

**How the address was found:** the Province Sud's AVPs filed on `data.gouv.nc`, found by search, tell candidates to apply «par internet : https://www.province-sud.nc/avpweb/app/avis-vacance-de-poste». Nothing was composed.

**Rules** (`robots.txt`, 02:36:05Z):
- `*` refuses `/wp-admin/`, the site search, the PDFs (`/*.pdf$`) and `/*?_responseMode=binary`.
- `/avpweb/avp/Avp` is allowed, `certain: True`.
- **No `Crawl-delay`** is written; the run makes one request.

**Terms:**
- `/mentions-legales/` (02:36:26Z): «La reproduction de tout ou partie de ce site par tout moyen … est formellement interdite sauf autorisation expresse du directeur de la publication».
- No robot or automation is named. Class `personal-use`.
- `/cgu/` covers the user accounts only.

## The adapter

- **The route is the list the page loads:** `GET /avpweb/avp/Avp`, the endpoint the Angular bundle names (`avp/Avp`, `searchAll`). No token is sent. One answer holds every notice: `{"data": [...], "success": true}`.
- **The record:**
  - the title, the reference (`idPs`) and the place (`siteLabel`: Nouméa 17, Bourail 5, La Foa 4… on 2026-12-21);
  - the direction and service, the civil-service body and its category (A/B/C);
  - the publication and closing days, written `+1100` and read as the notice writes them.
- **Open until the closing day, inclusive.** A notice that is not `PUBLICATION` is set aside.
- **`--query` is matched here**, since the endpoint has no search.
- **The address** is `/avpweb/app/avis-vacance-de-poste/<id>`, the bundle's own route.
- **Never:**
  - `createUser` and `updateUser`, which name the province's agents;
  - the PDF (`docPdf`, refused through `?_responseMode=binary`);
  - the application (`CandidatureWeb`, behind an account).

**Tests:** `tests/test_province_sud_nc.py`, offline.
