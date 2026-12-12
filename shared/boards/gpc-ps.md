# Board measurement — General Personnel Council, ديوان الموظفين العام (`www.gpc.pna.ps`, Palestine): the civil service's recruitment portal — **its vacancy list is empty on 2026-12-09 («لا يوجد بيانات حاليا»); the declared client fails on an incomplete certificate chain**; no adapter until it lists a vacancy (#1953)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.gpc.pna.ps -->
<!-- script: none -->
<!-- countries: PS -->
<!-- terms-read: none-found · https://www.gpc.pna.ps/ · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-09 14:15–14:16 UTC, no challenge marker: `/diwan/viewPublicAdvertismentsList.gpc` (the menu's «الوظائف الشاغرة») — a table «الشاغر / رقم الاعلان» whose one row reads «لا يوجد بيانات حاليا» (no data at present); `/robots.txt` 404 in the tab** — a zero is the board's state on the day · 2026-12-09 -->
<!-- witness: the list's own «لا يوجد بيانات حاليا» · 2026-12-09 -->

**Measured 2026-12-09 for Palestine's level 2; issue #1953.** Official civil-service
adverts posted by the Arab American University name the address: applications go through
«البوابة الالكترونية لديوان الموظفين العام (www.gpc.pna.ps)» or the «وظيفتي» mobile app.

**The declared client:** `https://www.gpc.pna.ps/` fails with `CERTIFICATE_VERIFY_FAILED`
(«unable to get local issuer certificate»), so the server does not send its intermediate
certificate. TLS is never bypassed. The guard reads `no-rules-tls`, `certain: False`.

**The tab:** this is a transport failure, not an anti-bot challenge, so the tab defeats
nothing. It was served `/diwan/index.gpc` with no challenge. Its own `fetch('/robots.txt')`
answered 404, so there are no rules. The home page's «وظائف شاغره عدد (N) في مدينة …» items
are news posts (`viewPublicEventPicInfo.gpc?id=…`), not the vacancy list, and were not read.

**Never read:** registration, login, the employee area and applications.

## What the terms of use say

Read on 2026-12-12, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the council's home page (it links a legal department, not terms). Nothing was found to quote; this is not a permission.
