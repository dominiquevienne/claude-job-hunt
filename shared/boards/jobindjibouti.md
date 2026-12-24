# Board measurement — Job in Djibouti (`www.jobindjibouti.com`, Djibouti): a local WorkScout board — **a browser recipe (#2757): our client gets a cookie check (409), a tab passes it by itself; on 2026-12-22 the list showed 8 offers, all 8 past their expiry date (newest expiry 15/11/2026)**

<!-- verified: 2026-12-22 -->

<!-- hosts: www.jobindjibouti.com -->
<!-- script: none -->
<!-- countries: DJ -->
<!-- terms-read: no-clause · https://www.jobindjibouti.com/conditions-generales-vente/ · 2026-12-22 -->
<!-- content: measured · **a real tab, 2026-12-22 18:20–18:22 UTC: `/jobs/` (linked from `/`) showed 8 offers, each with «Publié il y a N mois» and «Expire: DD/MM/YYYY»; all 8 had expired (expiries 24/09 to 15/11/2026). The list states no total and shows no pager. A stale board, read as such** · 2026-12-22 -->
<!-- witness: none — the list states no total («8 Emplois récents» is a sidebar widget, not the list); the 8 offers were counted on the page · 2026-12-22 -->
<!-- route: browser · 8 · 2026-12-22 -->

**What it is:** a local Djiboutian job board on WordPress, WorkScout theme with WP Job Manager. Its offers come from
NGOs (MSF), a hospital, schools and firms. Found on 2026-12-22 by a web search during the coverage pass on Djibouti.
Issue #2757.

## Our client gets a cookie check; a tab passes it by itself

`bin/fetch-body.py` on `/robots.txt` (18:20:01Z) got **409, 83 B, md5 `26267cd8990f`**: a one-line script that sets a
cookie and reloads the page. That check is served to our client; we do not replay its cookie (that would be passing an
antirobot by hand). In a real tab the same script runs without any click and the page then shows (Q75, the owner,
2026-12-21: a challenge that lifts by itself does not stop the reading). So the route is the browser.

Read in the tab after the check: `robots.txt` has `*` refusing WooCommerce paths, `/*?add-to-cart=` and `/wp-admin/`
(allowing `admin-ajax.php`). Our paths (`/`, `/jobs/`) are allowed. No `Crawl-delay`; the pace is ours.

## Terms

The root links «Conditions générales de vente», «Confidentialité» (`/confidentialite-2/`) and a «privacy-policy» link
that answers «Page non trouvée». All three were read in the tab BEFORE the list, on 2026-12-22. None names robots,
scraping, automated access, extraction or copying: `no-clause`. On by default.

## The recipe

0. **On by default.** Every address goes through the pause list first.
1. Open `https://www.jobindjibouti.com/jobs/` in the user's browser. If the page reloads by itself once, go on (Q75).
   If it asks for anything, or stays blank, stop: `checked_run.py browser jobindjibouti --listed 0 --antibot`.
2. Read the list `.job_listings`, one page of up to 50 (no pager). Each offer is a link `/poste/<slug>/` that shows,
   in this order: title, kind («CDI», «CDD», «Temps plein», «Consultance»), employer and/or place, «Publié il y a N
   mois», maybe «Fermé: DD/MM/YYYY», and «Expire: DD/MM/YYYY». **The ledger key is `jobindjibouti:<slug>`.**
3. **Emit by date:** an offer whose «Expire» date is before today is stale. Count it, say it, do not score it as
   open. On 2026-12-22 that was 8 of 8.
4. `checked_run.py browser jobindjibouti --listed <offers> --title <first title> --url <its address> --list-only`:
   an offer page is not opened, and the run says so.

**Never:** «Se connecter», «Créer un compte», the employer side («poster une offre»), the CV pages, or any URL
composed outside the page's own links.
