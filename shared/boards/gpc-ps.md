# Board adapter — General Personnel Council, ديوان الموظفين العام (`www.gpc.pna.ps`, Palestine): the civil service's recruitment portal — **a browser route: the declared client fails on the server's incomplete certificate chain, a tab is served the list; one vacancy on 2026-12-13, its deadline on the advert's page** (#1953)

<!-- verified: 2026-12-13 -->

<!-- hosts: www.gpc.pna.ps -->
<!-- script: none -->
<!-- countries: PS -->
<!-- terms-read: none-found · https://www.gpc.pna.ps/ · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-09 14:15–14:16 UTC, no challenge marker: `/diwan/viewPublicAdvertismentsList.gpc` (the menu's «الوظائف الشاغرة») — a table «الشاغر / رقم الاعلان» whose one row reads «لا يوجد بيانات حاليا» (no data at present); `/robots.txt` 404 in the tab** — a zero is the board's state on the day · 2026-12-09 -->
<!-- route: browser · 1 · 2026-12-13 -->
<!-- route-basis: the declared client fails TLS on the server's incomplete chain («unable to get local issuer certificate», 2026-12-09 and 2026-12-13); a real tab is served the list with no challenge, one vacancy (106/2026, deadline 2026-12-22 read on the advert's page); `checked_run.py browser gpc-ps` held at 18:56:40Z; recipe in «A browser route» · 2026-12-13 -->
<!-- witness: none — the list states no total · 2026-12-13 -->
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

## A browser route, with the recipe a sweep follows (2026-12-13, #1953)

**Measured by `code` on 2026-12-13.** HTTP shortly before the tab (the failed read printed no time; the first tab reading of the day came after it); the tab 18:56:00–18:56:40Z
(`checked_run.py tab` at 18:56:06Z, the list read at 18:56:30Z, the advert at 18:56:36Z,
`checked_run.py browser` at 18:56:40Z).

```
declared client   /diwan/viewPublicAdvertismentsList.gpc   CERTIFICATE_VERIFY_FAILED,
                  «unable to get local issuer certificate» — as on 2026-12-09
a real tab        the list         200, no challenge, ONE vacancy, no pager
                  the advert       /diwan/viewPublicAdvertismentInfoAll.gpc?vacancyNum=106/2026
                                   2 501 characters, «آخر موعد لتقديم الطلبات : 22-12-2026»
checked_run.py    tab: may be opened · browser: contract held, listed 1
```

**Why HTTP fails:** the server sends an incomplete certificate chain, without its
intermediate certificate (measured 2026-12-09 and 2026-12-13). The host does not refuse us.
A browser completes the chain itself and validates it; our verification is never disabled.
So the route is the browser, for that reason alone.

The one vacancy of 2026-12-13: «مدرب مهني / فئة رابعة عدد (1)» (a vocational trainer,
fourth grade, one post). It is at the Islamic orphanage of Al-Eizariya, for the Ministry
of Awqaf and Religious Affairs. Announcement 106/2026, applications until 2026-12-22.

### The recipe a sweep follows

1. `checked_run.py tab gpc-ps --url https://www.gpc.pna.ps/diwan/viewPublicAdvertismentsList.gpc`,
   then open that address. **If the page shows a challenge, stop without clicking:**
   `checked_run.py browser gpc-ps --antibot`. «لا يوجد بيانات حاليا» is an empty list, not
   a failure.
2. **Each row of the table is one announcement.** Its cells are the vacancy (title, the
   number of posts «عدد (N)», the place «مكان العمل»), the announcement number
   «رقم الاعلان», and the deadline «اخر موعد للتقديم». The row's «عرض» link goes to
   `/diwan/viewPublicAdvertismentInfoAll.gpc?vacancyNum=<number>`. The ledger key is
   `gpc-ps:<announcement number>`.
3. **The deadline.** On 2026-12-13 the list's deadline cell was empty, and the advert's
   page stated it («آخر موعد لتقديم الطلبات : DD-MM-YYYY»). Open the advert's page when
   the list leaves it empty. **If both are empty, the deadline is null. It is never
   inferred.** An announcement whose deadline has passed is not proposed.
4. **The page's forms are never submitted**: the search form (GET), the list's POST form
   and the login form. The list is read as the menu link serves it.
5. `checked_run.py browser gpc-ps --listed <rows> --title … --url … --text-chars …`, from
   the first advert. The list states no total; there is no witness.

**Never read:** registration, login, the employee area, applications, and the «وظيفتي»
app.

## What the terms of use say

Read on 2026-12-12, in a tab: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from the council's home page (it links a legal department, not terms). Nothing was found to quote; this is not a permission.
