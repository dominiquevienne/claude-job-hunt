# Board measurement — Ministry of the Public Service, «Vacancies» (`mps.gov.bb`, Barbados): the public service's own list, 4 posts read in a tab; the terms forbid data extraction, so the board is off by default

<!-- verified: 2026-12-19 -->

<!-- hosts: mps.gov.bb -->
<!-- script: none -->
<!-- countries: BB -->
<!-- terms-read: forbids-automation · https://mps.gov.bb/terms_conditions · 2026-12-19 -->
<!-- terms: forbids-automation · Restrictions: data mining, harvesting, extracting · 2026-12-19 -->
<!-- content: measured · `robots.txt` (13:56:44Z, 66 B): `*` `Allow: /`. `/People_Resourcing/jobs.php` (13:57:01Z, 53 585 B) holds the page and no posts: the posts arrive through the page's own POST to `scripts/get_jobs_list.php`, an HTML fragment that is not replayed. **One tab** on the same address (13:57Z, no challenge shown, nothing clicked): **4 posts on one page** («Previous 1 Next»): Deputy Principal, Samuel Jackman Prescod Institute; Temporary Post of Director, Human …; Transcription Officer; Chief Financial Officer, each «Apply By: 2026-12-31» with its ministry · 2026-12-19 -->
<!-- witness: the pager's single page, «1», under 4 cards · 2026-12-19 -->
<!-- route: browser · 4 · 2026-12-19 -->

**Found by the pilote's coverage of thin countries** (2026-12-19). This is the Barbados public
service's own vacancy list, the one the Ministry's home page links as «Job Opportunities». The
Labour Department's register (`labour-gov-bb.md`) and the closed Barbados job register
(`barbadosjobregister.md`) are other sources.

## Why the route is the browser

The page holds no posts. Its own script posts a search form to `scripts/get_jobs_list.php` and
pastes the HTML fragment it gets back. No `GET` address serves the list. The route is therefore a
tab, which shows the four cards with their deadlines and ministries.

## Refused in writing by the publisher

The publisher refuses automated access in its «Terms and Conditions», under «Restrictions»:

> «engaging in any data mining, data harvesting, data extracting or any other similar activity in relation to this Website»

<https://mps.gov.bb/terms_conditions>, read 2026-12-19. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes
`boards.mps-gov-bb.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), no
tab is opened on this board and the scan report names it as not read, with the clause. With the
line it is read in the user's name (the owner's decision of 2026-12-10, Q46, #2273). The refusal
stands either way. `robots.txt` allows everything to `*` and names no AI agent, so it does not
grant in writing what the terms refuse.

## Terms of use

*Read 2026-12-19 for #2273.* The «Terms and Conditions» linked from every page forbid data
mining, harvesting and extracting: the clause is quoted above. The result is `forbids-automation`.
