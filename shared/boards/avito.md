# Board — Avito, «Работа» (`www.avito.ru`, Russia), the largest Russian classifieds site and its job section: **QRATOR answers our client 429 on the root, and a real tab shows «Доступ ограничен: проблема с IP» with a «Пройти проверку» button**; no route until a fresh tab reads without it (#2799)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.avito.ru -->
<!-- script: none -->
<!-- countries: RU -->
<!-- terms-read: unreadable · https://www.avito.ru/ · 2026-12-23 -->
<!-- content: indeterminate · **0 pages of the board read on 1 host: `robots.txt` was read (14:09:35Z, 17 254 B, `server: QRATOR`, five groups, the `*` group leaves `/` and the job sections open); the root answered our client HTTP 429 (14:09:59Z, 34 382 B, QRATOR); a real tab on the root (~14:58Z) showed the page «Доступ ограничен: проблема с IP» with a button «Пройти проверку»** — nothing was clicked, and the terms, linked only from the pages behind it, were not reached · 2026-12-23 -->
<!-- route: none · a check shown to a real browser that waits for a click («Пройти проверку»), on 2026-12-23 (Q40: stopped, nothing clicked; Q75 does not apply). Remeasure on 2027-01-06: a fresh tab, the root only · 2026-12-23 -->
<!-- witness: none — no page of the board was read · 2026-12-23 -->

**What it is:** Avito's job section («Работа»: vacancies and résumés) on the largest Russian classifieds site. Found on 2026-12-23 through Lifehacker's list of Russian job sites (`lifehacker.ru/sajty-poiska-raboty/`), during the RU coverage pass ordered by the pilot. Issue #2799. It is not an hh node: no asset of the hh network appears on the host, and none of the cards that `grep -rla 'sort du faisable' shared/boards/` names covers it.

## What was measured

- **Rules** (`bin/fetch-body.py`, Claude-User, 14:09:35Z): 17 254 B, served by QRATOR. Five groups; the `*` group leaves `/` open.
- **Our HTTP client on the root** (14:09:59Z): **HTTP 429**, 34 382 B, QRATOR's page. Nothing of the board or of its terms was read.
- **A real tab on the root** (~14:58Z), opened under Q40 after the client's refusal:
  - The page is titled «Доступ ограничен: проблема с IP».
  - It says the page did not load because of the IP, and offers a button «Пройти проверку» (pass the check).
  - Its explanation is that very many requests come from the address, as when a robot or several people share it.
  - **Under Q40 the tab was closed and nothing was clicked.** The owner's Q75 (a check that lifts by itself is read after) does not reach a check that waits for a click.
- **The terms** were not reached: they are linked from the site's pages, which the check stands in front of. No address for them was composed.

## What would change it

A fresh tab on another day that shows the root with no check. Then the terms (from the root's own link, in their own tab) and the job section are read, in that order, and the card gets its route (a browser route at least). If the check shows again, the card stays `none`.
