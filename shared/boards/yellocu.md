# Board adapter — Yellocu (Cuba): not a job board

<!-- verified: 2026-09-07 -->

<!-- hosts: www.yellocu.com -->
<!-- script: none -->
<!-- countries: CU -->
<!-- terms-read: forbids-automation · https://www.yellocu.com/terms-of-use · 2026-12-13 -->
<!-- terms: forbids-automation · access by automated means · 2026-12-13 -->
<!-- content: out-of-domain · the site describes itself as `Local Business Network in Cuba | Online Business Directory`, and its homepage carries 0 occurrences of `empleo`, `trabajo`, `oferta`, `vacante`, `curriculum` or `contratar` · 2026-09-07 -->
<!-- witness: not applicable — nothing here is counted, because the object is not advertisements -->

**Cuba's country page listed this host among its job sources, ranked 5, «ouvert
— à construire». It is a business directory.**

## Refused in writing by the publisher

The publisher refuses automated access in its «Terms of use» (Global Business Directory LLC), among what the user must not do:

> «access Cuba Business Directory Website through any automated means (including, without limitation, through the use of scripts or webcrawlers)»

<https://www.yellocu.com/terms-of-use>, read 2026-12-13 by `bin/fetch-body.py`. No sum of money is named.

Only internet search engines are allowed automated access («Automated access … by or on behalf of internet search
engines is permitted»); this plugin is not one. The same publisher runs both directories, under the same text.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.yellocu.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).

## What it says it is, in its own words

```
<title>       Local Business Network in Cuba | Online Business Directory
description   Business Network in Cuba, Find Companies Near Me, Read Reviews
              and Write Reviews. List Your Business and Expand Your Reach.
```

## What its homepage contains

```
empleo 0 · trabajo 0 · oferta 0 · vacante 0 · curriculum 0 · contratar 0
/company/<n>   12 links
/category/…     Restaurants · Vehicle_services · Doctors_and_Clinics
                Department_stores · Legal_services · Real_estate_agents
                Construction · Hotels · Universities
```

**Not one employment category, and not one of the six Spanish words a Cuban
job site could not avoid.** The rules file opens (`Allow: /` under `*`, with
`/admin/`, `/user/*`, `/sign-in/*` and eleven more refused), so this is not a
refusal and not an access problem: **the object is not advertisements.**

## Why this is a delivery and not a gap

*The guard was open, the host answered, and a reader working from the country
page would have built an adapter and found nothing — or worse, counted company
pages as vacancies.* **`bestzambiajobs.com` is the precedent**: a domain
classified three times in one day from correct measurements taken on the wrong
object.

**The verdict of «is this a board» is taken by fetching, not by guarding.** A
`robots.txt` says nothing about what a host serves today.

*This card does not say Cuba is worse covered than it was.* It says one of
three named hosts was never a source, which makes `cubisima.md` the country's
coverage rather than one third of it.
