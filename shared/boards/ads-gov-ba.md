# Board measurement — Agencija za državnu službu BiH (`www.ads.gov.ba`, Bosnia and Herzegovina): the civil-service competitions of the State's institutions — **0 open and 2 361 closed, read in a tab on 2026-12-20; the API serves our client the application page, so only a tab reads it, and no route is declared while it holds nothing**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.ads.gov.ba, api.ads.gov.ba -->
<!-- script: none -->
<!-- route: none · the list is read in a tab only (the API serves our client the application page), and on 2026-12-20 it held 0 open competitions: a browser route to nothing is not declared · 2026-12-20 -->
<!-- countries: BA -->
<!-- terms-read: personal-use · https://www.ads.gov.ba/terms-and-conditions · 2026-12-20 -->
<!-- content: measured · **in a tab, 2026-12-20 13:46–13:48Z: the page's own `POST https://api.ads.gov.ba/Api/Vacancies/GetList` answered `total` 0 for `"Open"` and 2 361 for `"Closed"`** · 2026-12-20 -->
<!-- witness: `total` of the same POST, read in the tab · 2026-12-20 -->

**The State recruitment portal of Bosnia and Herzegovina.** The Civil Service Agency of BiH runs the competitions of the State-level institutions. The Federation and Republika Srpska have agencies of their own, which this card does not cover. Issue #2588, from step 2 of the pilot's order of 2026-12-20.

**How the address was found:** a public notice of the Indirect Taxation Authority (a PDF on `uino.gov.ba`, read by `bin/fetch-body.py` at 13:45:18Z) names `www.ads.gov.ba` and the e-recruitment system `www.konkursi.ads.gov.ba`. Nothing was composed.

**Rules:**
- `www.ads.gov.ba/robots.txt` and `api.ads.gov.ba/robots.txt` both answer 200 with the Angular application's page (13:46:49Z and 13:48:09Z), not with a rules file.
- `allowed()` reads that as `unrecognised`: open, `certain: False`.
- `www.konkursi.ads.gov.ba` gave `Network is unreachable` (13:46:48Z).

**Terms** (`/terms-and-conditions`, read in a tab): «Strogo je zabranjeno uzimanje i / ili umnožavanje sadržaja Portala u komercijalnu upotrebu ili u druge svrhe bez prethodnog pismenog ili elektroničkog odobrenja». They name no robot and no automation, so the class is `personal-use`.

## Why there is no script

- **Our client never received the list.** Between 14:32:06Z and 14:32:12Z, it sent the page's own request four times through an adapter's guard (`"Open"`; `"Closed"` pages 1, 2 and 48; `pageSize` 50).
- **Each answer was 200 with the application page:** 184 119 bytes, the same md5 four times (`1c63a789767acb18806ad5e3672a456d`). This is also the document `api.ads.gov.ba/robots.txt` serves.
- **The host serves that page to our client on every path and every method.** We do not change the identity we send, and did not look for which header makes the difference.
- **The pilot decided (2026-12-20):** no adapter; the board is read in a tab. A browser route is declared with its count once the tab shows an open competition. `test_core` refuses a route to zero.

## In the tab

- **`/open-vacancies` is the list.** Its request is `{"searchByStatus":"Open","pageNumber":1,"pageSize":9}`.
- **A record carries** `id`, `name`, `visibleFrom`, `deadline`, `pageViews`, `shortDescription`, `relativeUrl` and `content`.
- **«0 open» is the state of the board on 2026-12-20, not a failure.** Say so as it is at every reading, with the date.
