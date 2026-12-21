# Board measurement — Department of Labour of Saint Vincent and the Grenadines (`dol.gov.vc`): the national public employment service's «Current Vacancies» — **an empty category, read in a tab on 2026-12-21; our client is refused at TLS, and no route is declared while it holds nothing**

<!-- verified: 2026-12-21 -->

<!-- hosts: dol.gov.vc -->
<!-- script: none -->
<!-- route: none · the list is read in a tab only (our client fails TLS), and on 2026-12-21 it held nothing: a browser route to nothing is not declared · 2026-12-21 -->
<!-- countries: VC -->
<!-- terms-read: none-found · https://dol.gov.vc/dol/ · 2026-12-21 -->
<!-- content: measured · **in a tab, 2026-12-21 about 02:19Z: `/dol/index.php/employment` is the Joomla category «Employment Opportunities», and it says «There are no articles in this category»** · 2026-12-21 -->
<!-- witness: the category's own sentence, read in the tab · 2026-12-21 -->

**The Department of Labour of Saint Vincent and the Grenadines.** It is the country's public employment service and places
people in local and overseas work, including the Canadian seasonal agricultural programme. `gov-vc.md` named its listings as
a host to find. The national pass found it by search on 2026-12-21. Issue #2632.

## What was measured, 2026-12-21

- **Our client:** `bin/fetch-body.py https://dol.gov.vc/robots.txt` at about 02:1xZ: `CERTIFICATE_VERIFY_FAILED` (unable
  to get local issuer certificate). TLS is never weakened, so nothing is read over HTTP.
- **In a tab, about 02:19Z:** Chrome showed no certificate warning and no challenge.
  - `robots.txt`: **404**, so there are no rules, certain.
  - `/` redirects to `/dol/`. It links **no terms** (`none-found`, the page searched is the address on the header). Its
    «Current Vacancies» and «Employment» links both point to `/dol/index.php/employment`.
  - `/dol/index.php/employment`: the Joomla category «Employment Opportunities», **empty**.

## What comes next

A remeasure in a tab on **2026-12-28** (#2632). If the category has filled, the route becomes the browser and an adapter
follows. If it is still empty, the date moves.
