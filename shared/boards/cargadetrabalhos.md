# Board adapter — Carga de Trabalhos (`cargadetrabalhos.pt`, Portugal), communication, design and audiovisual: **`cargadetrabalhos.py` reads every page of `/ofertas/`, posts past their closing day counted apart** — off by default, its terms forbid automated access

<!-- verified: 2026-12-23 -->

<!-- hosts: cargadetrabalhos.pt -->
<!-- script: cargadetrabalhos.py -->
<!-- countries: PT -->
<!-- terms-read: forbids-automation · https://cargadetrabalhos.pt/termos-e-condicoes/ · 2026-12-10 -->
<!-- terms: forbids-automation · the terms and conditions · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/ofertas/` (2026-12-23 18:42:11Z) states «1–20 de 114 ofertas» and carries 20 adverts with title, company, type, place, category, posted and closing day; the jobs sitemap lists 124 · 2026-12-23 -->
<!-- witness: the page's own 114 against 124 in the jobs sitemap; featured adverts sit outside the count · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2141)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## Refused in writing by the publisher

The publisher forbids automated access in its terms and conditions:

> «É proibido o uso de robôs, bots ou qualquer ferramenta automatizada para aceder ou manipular o site.»

In English: the use of robots, bots or any automated tool to access or manipulate the site is forbidden.

<https://cargadetrabalhos.pt/termos-e-condicoes/>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.cargadetrabalhos.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `cargadetrabalhos.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause.

## The route (2026-12-23, five requests by `bin/fetch-body.py`, 18:41:1x–18:42:11Z, under a pause lift from the pilot)

- **Rules:** `*` allows `/` and refuses `/wp-admin/`; one sitemap index. No `Crawl-delay`: 3 s of our own.
- **The sitemap index** names a jobs file (`…-noo_job-1.xml`, 124 adverts under `/ofertas/<slug>/`) and **CV files (`…-noo_resume-…`), never opened**.
- **One advert** carries microdata (`datePosted`, `validThrough`, `employmentType`, `jobLocation`) and a related-jobs block in the list's own template. One related post, closed on 2026-11-27, was still shown: **a closed post stays on the site**.
- **`/ofertas/`:** «1–20 de 114 ofertas», 20 `<article class="… noo_job …">` a page (the Noo JobMonster theme), each with title, company, type, place, category, a `datetime`, and «23 de Dezembro, 2026 - 23 de Janeiro, 2027». The pager is written `https://cargadetrabalhos.pt/ofertas/page/N/` (6 pages that day).

## The adapter

```
python3 skills/job-scan/scripts/cargadetrabalhos.py list [--limit N]
```

- **Reads `/ofertas/` and every page its pager links**, to the end. The address guard refuses anything but the list and `/ofertas/page/N/` before sending: no advert, no sitemap, never a CV.
- **Emits each advert**, repeats taken out; **posts past their closing day are counted apart**. Every run says the adverts read against the site's own total, and that the sitemap counts featured adverts outside it.
- **The record:** `cargadetrabalhos:<slug>`, the address, title, employer, place (as typed: «Lisboa» and «Lisbon» both occur), type (internships are «Estágio Profissional»), category, posted, closes.
- **Exits:** 2 no advert read; 6 a page fails, an advert's dates do not read (named), or fewer adverts than the site states; 7 off by default, a refused rule or address; 8 unreadable rules.

## The measurement of 2026-12-10 (ab)

`/ofertas/` (200, 07:22:17 UTC) stated «1–20 de 129 ofertas»; its pager went to 7 and page 2 repeated none of page 1; the jobs sitemap held 141 adverts. Guides still link the older `.net` host, which was not asked.

**Ticket:** #2141 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
