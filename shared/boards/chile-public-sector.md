# Chile — the public-sector portals: `www.trabajaenelestado.cl` has had an adapter since 2026-09-14 (#302), and why the other four still have none

<!-- verified: 2026-12-09 -->
<!-- hosts: sence.gob.cl, www.trabajaenelestado.cl, www.practicasparachile.cl, directoresparachile.cl, adp.serviciocivil.cl, www.empleospublicos.cl -->
<!-- countries: CL -->
<!-- terms-read: none-found · https://sence.gob.cl/ · 2026-12-13 -->
<!-- content: measured · **re-measured 2026-12-09 (level 6), guards before 20:51:49 UTC: `adp.serviciocivil.cl` still `Disallow: /` (host closed, read); `directoresparachile.cl` and `www.empleospublicos.cl` no longer serve their `Disallow: /` — robots.txt answers 403 (`no-rules-403`, an absence of rules under #283), and `/` answers our client nginx's default 403 (118 B, md5 bad2e8579dcd, ×2 each). In a tab: Directores para Chile is served, 81 open calls (its own card, `directoresparachile.md`, browser route); Empleos Públicos is served, «280 Convocatorias — Mostrando 12 de 280» on its home page (tab closed before 20:52:56 UTC), no route declared; `www.practicasparachile.cl` 200 ×2 (16 112 B, md5 0050a75ac2e6 identical; internships, never mixed); `sence.gob.cl` rules read, allowed** · 2026-12-09 -->
<!-- witness: Empleos Públicos' own «Mostrando 12 de 280 resultados disponibles» beside its «280 Convocatorias», read once in a tab; Directores para Chile's witness is on its own card · 2026-12-09 -->

Five Chilean portals were assessed for an adapter on 2026-09-03. **None of
them yields one, and each fails for a different reason.**

**This card declares no adapter, and that is the finding, not an omission.**
`icims.py` appears once below as a *comparison* — it warns aloud when an
employer's two hosts disagree — and it was briefly declared here as this
card's script on 2026-09-04. That was wrong, and wrong in the exact way this
repository had just finished correcting elsewhere: **a cross-reference read as
a declaration.** This card exists so
the next person does not spend the day finding that out again — and so that
"no adapter" is never read as "nobody looked".

**Chile is covered**: `bne-cl.md` reads 7 928 advertisements from the Bolsa
Nacional de Empleo, which is the national board and the one every portal below
points people at.

## The five, and the layer each one stops at

| portal | what stops it |
|---|---|
| `sence.gob.cl` | **not a job board** |
| `directoresparachile.cl` | `User-agent: * / Disallow: /` |
| `adp.serviciocivil.cl` | `User-agent: * / Disallow: /` |
| `www.trabajaenelestado.cl` | 403 on its own rules file |
| `www.practicasparachile.cl` | its data belongs to a host that refuses |

### `sence.gob.cl` — the training service, not a board

SENCE is the *Servicio Nacional de Capacitación y Empleo*, and the
capacitación half is what it publishes: courses, subsidies, benefits. Its
robots.txt is an ordinary Drupal one — 36 path refusals to `*`, nothing
blanket, `Crawl-delay: 10`.

**But `/personas/buscaempleo`, its page for jobseekers, links out**: to
`bne.cl` — already covered — and to `empleospublicos.cl`. **There is nothing
here to adapt.** Writing one anyway would have produced a "board" returning
training courses, which is worse than none: it would look like ads and count
like ads.

### `directoresparachile.cl` and `adp.serviciocivil.cl` — closed, evenly

Both publish `User-agent: * / Disallow: /`. **A refusal aimed at everyone, not
at a named crawler**, and the intention behind it does not change its effect.
Not swept. Nothing further was requested from either.

### `www.trabajaenelestado.cl` — 403, and the apex does not exist

`trabajaenelestado.cl` does not resolve at all; only the `www.` form does, as
a CloudFront alias. Its `/robots.txt` answers **403 with 111 bytes of S3
`AccessDenied`** — with browser headers, so this is not header sniffing.

Under this repository's rule a 403 is a refusal, **which departs from RFC 9309
§2.3.1.3 on purpose** (`_robots.py` says why). The guard reports that this
particular 403 carries an object-storage error document, so the file may
simply be absent from the bucket — **a hint, not a finding.** It stays refused.

**And the pair below it is the argument for reading these one host at a time**:
`www.practicasparachile.cl` is the *same* stack with the *same* missing file,
and answers 200 with its own SPA shell because its distribution has a custom
error page. Same absence, opposite HTTP status.

### `www.practicasparachile.cl` — open, readable, and still not ours

The one of the five that passes the guard. Its `/robots.txt` returns the site's
own 16 kB HTML shell, so no rules were read; **an unreadable file is not a
refusal**, and the verdict permits.

`convocatorias.html` carries no offers. The listing is fetched by the page
from **`apisqa.empleospublicos.cl`**, an Elasticsearch `_search` endpoint, and
that host publishes no robots.txt either.

**That is where it stops.** `www.empleospublicos.cl` and `empleospublicos.cl`
— the operator of that data — publish **`User-agent: * / Disallow: /`**.
Reading the same records through an API host that merely omits a rules file
would be **choosing the host that says yes**, which this repository already
refuses to do: `icims.py` warns aloud when an employer's two hosts disagree,
precisely so that the convenient one is never picked quietly.

**The refusal is the operator's, and it is the whole reason.** The endpoint's
own state is a separate matter and is not a licence — see below.

## One thing to report to the operator, not to build on

The `_search` endpoint is reached with a header the page hardcodes as
`X-API-KEY: cambia-este-token` — *"change this token"* — and the page sends a
Painless `_script` sort in its query body, so the proxy forwards arbitrary
query DSL from the public internet.

**Nothing here was probed beyond reading the page's own source.** No request
was sent to that endpoint. It is recorded because a site's own placeholder,
visible in its published HTML, is worth telling its owner about — and because
an adapter built on it would rest on something that is going to change.

**It is not the reason there is no adapter.** The reason is one line above:
the operator says `Disallow: /`.

## `sence.gob.cl` asks for ten seconds, and nothing here calls it

Measured 2026-09-05 with `bin/fetch-body.py`, provenance beside the body:
`User-agent: * / Crawl-delay: 10`, in a file whose own comment says it exists
*"to prevent the crawling and indexing of certain parts of your site"*.

**This is recorded and not acted on, because there is no adapter to pace.** It
is one of six hosts among the 146 named by our cards that set a delay binding
this project, and the only one of the six with no script behind it. **Writing a
caller so the delay could be honoured would be fabricating the very thing this
card exists to say does not exist** — see the title.

If an adapter is ever built here, `_pace.Pace` reads the ten seconds from the
host at run time; the number is not to be copied into the source.

## 2026-09-13 — #283: the S3 `AccessDenied` on `www.trabajaenelestado.cl/robots.txt` is the general case now, and the transport answers 200

The 111-byte S3 `AccessDenied` on the rules file — the exception this
repository measured the day the 403 rule shipped (2026-09-04) — is what
every 403 on a rules file is since #283 (owner's decision of 2026-09-13): an
absence of rules, `no-rules-403`, `certain: False`. Under the new guard the
root answers **200, 40 102 B, byte-identical twice** (15:30:12Z,
15:30:14Z — «Trabaja en el Estado | Servicio Civil», an SPA whose data
route is `elastic.serviciocivil.cl/listado_teee/_doc/_search`, named in the
page). *Served; the data route and its own rules are the adapter's first
question, not this card's.*

## 2026-09-14 — #302: Trabaja en el Estado has an adapter, and this card's title is now history for one of the five

`trabajaenelestado.py` (`trabajaenelestado.md`) reads the index the page
queries itself — `elastic.serviciocivil.cl`, no rule written — with the
page's own filters and a plain sort: 349 open calls stated and emitted on
2026-09-14. **What this card said still holds for the rest**: the detail
addresses are on `www.empleospublicos.cl`, which says `Disallow: /`, and
the adapter emits them as data and never fetches them; the four other
portals have no adapter, for the reasons above.

**2026-11-03 — and the HEAD followed only today, fifty days after this section declared it history.** The first line of this card read, until then: « Chile — the public-sector portals, and why none of them has an adapter ». *The body was right the whole time — it names `trabajaenelestado.py`, it says the four other portals have no adapter, and the heading above says the title is history — so nothing here was ever measured wrong; only the TITLE was never carried.* **And it moved no ratio, which is why it survived: `country-boards.py` reads the `script:` FIELD and never the H1 (#1219 made that deliberate), so a stale head is INERT for the tooling and FIRST for the reader.** The direction is the expensive one of the three: it makes nobody refuse, it makes a session write an adapter that already ships.

## 2026-12-09 — level 6: two «Disallow: /» are no longer served

The guards were read before 20:51:49 UTC.
- **`adp.serviciocivil.cl`** still reads `User-agent: * / Disallow: /`. It is closed, by a written rule.
- **`directoresparachile.cl`** and **`www.empleospublicos.cl`** no longer serve the `Disallow: /` this
  card recorded on 2026-09-03. Their robots.txt answers **403**, which is an absence of rules under #283
  (`no-rules-403`, `certain: False`). Their `/` answers our client with **nginx's default 403** (118 B,
  md5 bad2e8579dcd), identical twice on each host. That is the same body as Catho's and Empleate's,
  and it is nginx's page, not a shared provider.
- **In a real browser tab, one navigation each:**
  - Directores para Chile was served: «Convocatorias Abiertas 81 resultados encontrados», 81 rows. It
    now has its own card, `directoresparachile.md`, with a browser route.
  - Empleos Públicos was served: «280 Convocatorias», «Mostrando 12 de 280 resultados disponibles».
    No route is declared on this card. `trabajaenelestado.md` already emits 255 addresses on this host as data,
    from the Servicio Civil's index. A second tab (closed before 21:13:31 UTC) compared them:
    «Mostrando 24 de 280» after one scroll, ids 145024 to 145419, and **0 of the 24 is among those 255**
    (highest id 140734), which are all closed (#2080). So the live calls of this host are covered by no
    adapter. They now have a card and a tab recipe: `empleospublicos-cl.md`.
- `www.practicasparachile.cl` answers 200 ×2 (16 112 B, md5 0050a75ac2e6). It lists internships,
  which are never mixed with adverts.
- `sence.gob.cl`: its rules were read and the path is allowed. It is still not a board.

## Terms of use, host by host

Searched on 2026-12-13 between 10:59:40 and 11:00:07Z (#2273), one attempt per host. **No host of this card links terms of use from its home page.**

| host | what was read |
| :-- | :-- |
| `sence.gob.cl` | home 200: links only «Política de privacidad»; no terms |
| `www.trabajaenelestado.cl` | home 200: no terms, no legal link; `robots.txt` answered 403, an absence of rules (#283) |
| `www.practicasparachile.cl` | home 200: «Condiciones de Uso» and «Políticas de Privacidad» link to `#`, no address; `/robots.txt` serves the home page itself |
| `directoresparachile.cl` | **not read**: 403 on `robots.txt` and on the home page — see its own card |
| `www.empleospublicos.cl` | **not read**: 403 on `robots.txt` and on the home page — see its own card |
| `adp.serviciocivil.cl` | **not read**: no answer |

The result `none-found` holds for the three hosts read. The three others go to the failure review of 2026-12-16; not read is not forbidden.
