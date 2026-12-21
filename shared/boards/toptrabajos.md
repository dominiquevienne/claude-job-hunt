# Board adapter — TopTrabajos (`www.toptrabajos.com`, thirteen instances: AR, CR, DO, EC, NI, PE, PY, GT, SV, BO, UY, VE, HN): shipped as `toptrabajos.py` — **each instance's list and the pager it writes; the other instances' cards a list also shows are counted apart, and emitted + set aside equals the board's own count on all ten — 628 emitted**

<!-- verified: 2026-12-20 -->

<!-- hosts: www.toptrabajos.com -->
<!-- script: toptrabajos.py -->
<!-- countries: AR CR DO EC NI PE PY GT SV BO UY VE HN -->
<!-- terms-read: forbids-automation · https://www.toptrabajos.com/blog/terminos-del-servicio/ · 2026-12-10 -->
<!-- content: measured · **UY and VE added 2026-12-20 (one Q56 read, the host's development pause lifted by the pilote for it): `toptrabajos.py list --country UY,VE --limit 5`, exit 0, ended 14:54:41Z, through a throwaway config that wrote `terms_acknowledged` (deleted after) — UY «29 empleos encontrados», 2 pages, 29 cards of which 21 other instances, 5 emitted (the limit); VE «50 empleos encontrados», 3 pages, 50 cards of which 15 other instances, 5 emitted (the limit)** · 2026-12-20 -->
<!-- content: measured · **HN added 2026-12-20 (one Q56 read, the pause lifted by the pilote for it): `toptrabajos.py list --country HN`, alone and without `--limit`, exit 0, 18:06:25–18:06:32Z, through a throwaway config that wrote `terms_acknowledged` (deleted after) — «76 empleos encontrados», 4 pages read as the pager wrote them, 76 distinct cards of which 19 other instances (VE 6, SV 5, MX 4, CO 3, AR 1), 0 older than 60 days, 0 unreadable, 2 with no readable date, 57 emitted; emitted + set aside = 76, the board's own count** · 2026-12-20 -->
<!-- content: measured · **`toptrabajos.py list --country AR,CR,DO,EC,NI,PE,PY,GT,SV,BO`, 2026-12-10 07:33:04–07:34:39Z, exit 0 — emitted / set aside (other instances) / stated: AR 23 / 22 / 45; CR 7 / 23 / 30; DO 44 / 23 / 67; EC 14 / 23 / 37; NI 85 / 23 / 108; PE 126 / 23 / 149; PY 6 / 23 / 29; GT 130 / 22 / 152; SV 188 / 19 / 207; BO 5 / 23 / 28. 628 emitted; 0 unread pages, 0 cards that do not read, 0 posted more than 60 days ago; 27 cards with no date (emitted, `posted` null).** The day before, the first eight gave 434 (19:47:10–19:51:30Z) · 2026-12-10 -->
<!-- witness: the board's own «N empleos encontrados» on each instance — met exactly by emitted + set aside, on all ten · 2026-12-10 -->
<!-- terms: forbids-automation · Sección 9 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, Sección 9:

> «se prohíbe el uso del sitio o su contenido: […] Para generar correo no deseado, suplantación de identidad o rastreo automatizado no autorizado.»

In English: it is forbidden to use the site or its content […] to produce spam, identity theft or unauthorised automated crawling.

<https://www.toptrabajos.com/blog/terminos-del-servicio/>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.toptrabajos.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `toptrabajos.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**What it is:** a Latin American job board with one instance per country (`/<cc>/empleos`).
Many visible titles are at-home gigs («… a domicilio independiente …»). They are emitted as the
board shows them, marked `independent`.

**The rules:** Claude-User falls under `*`, and ClaudeBot under its own group; both allow
`/<cc>/empleos`. `/curriculum` is never asked: the adapter refuses it before any request.

**The route:** the entry is the **unfiltered** `/<cc>/empleos`. Search results name PE and PY
with `?type=full_time`, but the unfiltered list is the one that page links. The list prints «N
empleos encontrados», shows 20 cards a page (`<div data-row="<id>">`), newest first, and writes
`?pagina=N`. The walk follows the pages it writes. No number is composed. 2 s between requests.

**The other instances:** every list also shows about 23 adverts from other instances, mostly
remote roles (`/ve/`, `/mx/`, `/sv/`, `/co/`, `/gt/`, `/ar/`). The walk keeps only its own
instance's cards and counts the rest by instance. **On all ten, emitted + set aside equals the
board's count exactly.** ab saw no total on GT; the adapter reads it when the page prints one, and says so when it does not.
**So the board's count is not a country's:** Bolivia's list states 28, and 5 of them are Bolivian.

**The card's shape varies, so the adapter reads it from the «employer · place» span.** React
writes that span as `name<!-- --> · <!-- -->place`, and that marker finds it:
- a card with a logo has no initials span;
- a featured card («vacante destacada», emitted as `featured`) adds an icon before the salary;
- a title may itself hold « · »;
- the date span may be empty.
A first version read the fields by position and missed 8 to 37 cards per instance.

**The record:** title, employer, place, salary and contract as shown, and the posting date as
shown («Hoy», «Ayer», «7 dic», «7 de dic»), read as `posted`. A month later than the current one
belongs to last year. The board writes no close date, so an advert posted more than
`--max-age` days ago (60 by default) is counted apart and not emitted; on 2026-12-10 there were none, and
the oldest dated advert of SV was 59 days old. An undated one is emitted and counted. No advert page is opened.
