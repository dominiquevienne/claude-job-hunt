# Board adapter — TopTrabajos (`www.toptrabajos.com`, eight instances: AR, CR, DO, EC, NI, PE, PY, GT): shipped as `toptrabajos.py` — **each instance's list and the pager it writes; the other instances' cards a list also shows are counted apart, and emitted + set aside equals the board's own count on all eight — 434 emitted**

<!-- verified: 2026-12-09 -->

<!-- hosts: www.toptrabajos.com -->
<!-- script: toptrabajos.py -->
<!-- countries: AR CR DO EC NI PE PY GT -->
<!-- content: measured · **`toptrabajos.py list --country AR,CR,DO,EC,NI,PE,PY`, 2026-12-09 19:47:10–19:48:02Z, exit 0 — emitted / set aside (other instances) / stated: AR 23 / 22 / 45; CR 8 / 23 / 31; DO 43 / 23 / 66; EC 13 / 23 / 36; NI 85 / 23 / 108; PE 126 / 23 / 149; PY 6 / 23 / 29; and `--country GT`, 19:51:16–19:51:30Z, exit 0: GT 130 / 22 / 152. 0 unread pages, 0 cards that do not read; 18 cards with no date (emitted, `posted` null); 434 emitted (304 + 130), 12 featured among the first 304, 4 «independiente».** Earlier measurements (#1996, ab): AR 16:10:11Z, CR/DO/EC 16:49:5xZ, NI 17:37:16Z, PE 17:39:42Z, PY 17:45:59Z; GT named by the pilote, its page 1 writing `?pagina=2 … 8`; all 200 as Claude-User, no challenge · 2026-12-09 -->
<!-- witness: the board's own «N empleos encontrados» on each instance — met exactly by emitted + set aside · 2026-12-09 -->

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
instance's cards and counts the rest by instance. **On all eight, emitted + set aside equals the
board's count exactly.** ab saw no total on GT; the adapter reads it when the page prints one, and says so when it does not.

**The card's shape varies, so the adapter reads it from the «employer · place» span.** React
writes that span as `name<!-- --> · <!-- -->place`, and that marker finds it:
- a card with a logo has no initials span;
- a featured card («vacante destacada», emitted as `featured`) adds an icon before the salary;
- a title may itself hold « · »;
- the date span may be empty.
A first version read the fields by position and missed 8 to 37 cards per instance.

**The record:** title, employer, place, salary and contract as shown, and the posting date as
shown («Hoy», «Ayer», «7 dic», «7 de dic»), read as `posted`. A month later than the current one
belongs to last year. The board writes no close date, so a listed advert is taken as open. No
advert page is opened.
