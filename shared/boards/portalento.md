# Board adapter — Portalento (`www.portalento.es`, Spain): Inserta Empleo / Fundación ONCE, the disability-employment board — shipped as `portalento.py`; the declared sitemap dates nothing, so each advert is emitted while its OWN deadline has not passed, and the placement body that owns the board is carried as the placer, never as the employer

<!-- verified: 2026-12-07 -->

<!-- hosts: www.portalento.es -->
<!-- script: portalento.py -->
<!-- host-forms: www.portalento.es -->
<!-- host-forms-basis: read — `portalento.py:BASE`, a single literal; the sitemap's own `<loc>` are all on `www.` · 2026-12-07 -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://www.portalento.es/Aviso-Legal.aspx · 2026-12-10 -->
<!-- content: measured · 608 of 608 sitemap adverts read by `portalento.py jobs --include-closed` on 2026-12-07 22:16–22:36Z: 608 open by their own deadline, 0 past it, 0 without one; 0 gone, 0 unreadable; 594 in `/Candidatos/`, 14 in `/Universitarios/`; 555 placed by «Inserta Empleo» with the employer left empty, 53 naming an employer; 596 with a salary in € on the page; oldest `datePosted` 2025-06-24; 582 adverts in the sitemap on 2026-10-05 · 2026-12-07 -->

<!-- witness: none — the board states no count anywhere, and the listing that would state one is a WebForms search page that returns no result without a postback; 608 is the sitemap's extent in distinct adverts · 2026-12-07 -->

## Shipped 2026-12-07 — `portalento.py`, and the deadline decides

**What it does.** Reads the DECLARED `sitemap_ofertas.xml` — 637 `<loc>` on 2026-12-07, in TWO sections of one shape, `/Candidatos/Ofertas/Detalle/<slug>/<guid>` and `/Universitarios/Ofertas/Detalle/<slug>/<guid>` (the graduates' board, carried as `section`) — then each advert's page: its `JobPosting` and its labelled fields, `<strong>Label: </strong>value</p>`.

**The deadline decides, not the date.** `Inscripción hasta: dd/mm/yyyy` is on the advert; `jobs` emits an advert while that date is today or later (UTC), counts the others, and `--include-closed` emits them with `open: false`. An advert without the field is emitted with `open: null`, never guessed. *`datePosted` does not decide: an advert published 2025-06-24 read «Inscripción hasta: 30/12/2026».*

**The intermediary.** `hiringOrganization` is a bare string; when it reads «Inserta Empleo» it is carried as `placed_by` and `employer` stays empty — the board's owner places, it does not employ (#971). Any other name is the `employer`.

**The salary is on the page, not in the JSON-LD.** «Salario bruto: Entre dd.ddd € y dd.ddd €» or «Hasta dd.ddd €»: carried as `salary_text`, and as `salary_min`/`salary_max` with `salary_currency` EUR only where «€» follows the figures. No period is stated, so none is set.

**Live run 2026-12-07 22:16–22:36Z (608 adverts, 2 s apart):** 608 open, 0 closed, 0 without a deadline; 555 placed by «Inserta Empleo», 53 naming an employer; 596 with a salary; 0 gone, 0 unreadable.

## Measured 2026-10-05 — the enumerator is declared, and the employer field is filled by the intermediary

```
robots.txt            4 597 o   groupe *, aucun agent d'IA nomme, aucun Crawl-delay
                                declare 5 sitemaps, dont sitemap_ofertas.xml
sitemap_ofertas.xml  97 702 o   582 <loc>, /Candidatos/Ofertas/Detalle/<slug>/<guid>
                                AUCUN lastmod — l'enumerateur ne date rien
/Candidatos/Ofertas  40 287 o   0 lien d'annonce, 0 <article>, __VIEWSTATE x4
8 annonces lues                 8/8 portent un JobPosting
  hiringOrganization            « Inserta Empleo »  8/8
  datePosted                    2026-03-30 … 2026-10-02, present partout
  baseSalary / validThrough     null 7/7
  jobLocation.address           une CHAINE, pas un PostalAddress
```

**Found by the Spain pass of #949.** The country page carried this host as «&nbsp;à construire&nbsp;» and
named its value precisely: *«&nbsp;les employeurs soumis à l'obligation d'emploi y publient ce qu'ils
ne publient nulle part ailleurs&nbsp;»*. **That is why it was taken before bigger boards — the
ordering is additivity, not volume** (`shared/false-zero-cost.md`): its absence is a hole, not a
duplicate.

### The employer field is filled, and filled by the intermediary

**«&nbsp;Inserta Empleo&nbsp;» on 8 of 8** — Fundación ONCE's placement arm, which is who *places* the
worker, not who *employs* them.

> **The empty field is honest; the field filled by the intermediary is not, and it is the second
> that never gets a warning** — because no automatic check fires on a non-empty string.

*This is the defect the Spain page already documented for InfoEmpleo («&nbsp;ANANDA GESTION ETT&nbsp;»):
a real, verifiable name, and the company where the candidate will actually work is still not
named.* **Here it is not one advert in three, it is all of them, and it is structural rather than
accidental: the board belongs to the placement body.** *So an adapter must carry the name as what
it is — the placer — and must not let it occupy a field a reader will take for the employer.*

### The sitemap cannot date anything, and the advert can

**Zero `lastmod` in 582 rows.** *So the Manfred question (#949, `getmanfred.md`) — «&nbsp;is this
index an archive?&nbsp;» — cannot be answered from the enumerator here at all.* **But every advert
states `datePosted`, and the eight read span 2026-03-30 to 2026-10-02.** *Six months, so the 582
are plainly not all fresh; the difference from Manfred is that the discriminant EXISTS and sits one
request away, on the advert itself.*

| board | enumerator dates? | advert dates? | so freshness is |
| :-- | :-- | :-- | :-- |
| Manfred (#949) | `lastmod` over SIX years | not yet read | measurable on the index, coarsely |
| **Portalento** | **none at all** | **`datePosted` on 8/8** | **measurable per advert, exactly** |

### Zero advert links on the listing is a SIGNATURE, not a content

`/Candidatos/Ofertas` is titled «&nbsp;Búsqueda de ofertas&nbsp;» and carries **no** advert link, **no**
`<article>`, and **`__VIEWSTATE` four times**. *ASP.NET WebForms: the results arrive through
`__doPostBack`, and the advert identity lives in hidden fields.* **Counting links on markup that
does not use them returns a perfect false negative — 200, clean parse, no exception, and a quiet
wrong conclusion.** *The repository has paid for this twice (Inertia.js, then WebForms).*

**It costs nothing here, because the declared sitemap bypasses the listing entirely** — but it is
written down so that nobody re-measures the listing and concludes the board is empty.

### What an adapter would do

```
route   : http — sitemap_ofertas.xml is DECLARED: 582 adverts for one request,
          then one request per advert for its JobPosting. 2 s pace (none written).
carries : title, datePosted, employmentType, and the location as the STRING the board
          writes (no PostalAddress to unpack — a reader expecting one gets nothing)
NEVER   : no salary (null 8/8) and no deadline (null) are to be invented
          and `hiringOrganization` is NOT emitted as the employer: it is «Inserta Empleo»
          on every advert, so it is carried as the PLACER or not at all
no count: the board states none, and the only page that could is a postback search
```

**Measured 2026-10-05 by the declared client, the guard on each exact path first,
`bin/fetch-body.py`, provenance beside every body.** *Eight adverts read: the first row of the
sitemap plus seven drawn with a fixed seed — a sample, named as one, not the 582.* *A measurement,
not an adapter.*

```
_robots.verdict('www.portalento.es')   state: read, certain: True, group '*', delay: None
GET /sitemap_ofertas.xml               200, 582 <loc>, 0 lastmod
GET /Candidatos/Ofertas                200, 0 advert link, __VIEWSTATE x4
GET /Candidatos/Ofertas/Detalle/…      200 x8, JobPosting 8/8
```
