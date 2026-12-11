# Board adapter — Poslovi Infostud (`poslovi.infostud.com`, Serbia): the country's leading private job board — shipped as `infostud_rs.py`: **the list in `__NEXT_DATA__`, walked to the last page it writes — 2 602 distinct read against 2 601 stated on 2026-12-09**

<!-- verified: 2026-12-09 -->

<!-- hosts: poslovi.infostud.com -->
<!-- script: infostud_rs.py -->
<!-- countries: RS -->
<!-- terms-read: forbids-automation · https://nalog.infostud.com/privatnost-uslovi#uslovi-koriscenja · 2026-12-10 -->
<!-- content: measured · **`infostud_rs.py list` walked `/oglasi-za-posao` to `?page=87`, 2026-12-09 14:13:21–14:16:14Z, exit 0: 2 602 distinct ads read against `totalPrimaryItems` 2 601 (1 over, a list that moves during the walk), 0 page unread, 0 past its `expirationDate`, 2 602 emitted.** ab's measurement of 14:05Z (2 596, 86 × 30 + 16, equal) is kept below. · 2026-12-09 -->
<!-- witness: the list's own `totalPrimaryItems` · 2026-12-09 -->
<!-- terms: forbids-automation · «Smernice», the list of what is not allowed · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Smernice», the list of what is not allowed:

> «bilo koje automatsko korišćenje sistema, kao što je, ali ne ograničavajući se na korišćenje skripti za slanje slika ili video zapisa»

In English: any automated use of the system, such as, but not limited to, using scripts to send pictures or videos.

<https://nalog.infostud.com/privatnost-uslovi#uslovi-koriscenja>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Terms of 2026-08-14, which name `poslovi.infostud.com`; read in a tab, since a script draws the page.

**Off by default.** Until the user writes `boards.infostud-rs.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `infostud_rs.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

## Shipped 2026-12-09 (#1948): `infostud_rs.py`

**The walk.** Page 1's `__NEXT_DATA__` gives `totalPrimaryItems` and writes the pager
(`?page=2`, `?page=3`, `?page=4`, `?page=87`). The adapter walks to the highest page it writes,
reading `jobs.primary` (30 a page). `jobs.hotSlot` (3 promoted ads, which repeat primary ads
found on other pages) is not read. Distinct ids are printed against the stated total.

**The record is an allow-list (`KEEP`):** id, title, employer (`companyName`), location, posted
(`onlineViewDate`), closes (`expirationDate`), salary text when written, the category's English
name, and the hybrid / remote / fieldwork flags. **An ad past its `expirationDate` is not
emitted.** Never: `textAdSnippet`, `jobSummary`, application fields, `debugData`.

| 2026-12-09 14:13:21–14:16:14Z, live | |
|---|--:|
| pages walked | 87 |
| distinct ads read | 2 602 |
| `totalPrimaryItems` (page 1) | 2 601 |
| past their expiry | 0 |
| emitted | 2 602 |

`--limit N` stops the walk once N distinct ads are read, and says so.

**Measured 2026-12-09 for Serbia's level «the lowest first»; issue #1948.** The address comes
from a web search, and the parent company's own site names it among its boards.

**The rules** (`/robots.txt`, 200, 4 152 B, 14:06:05Z): a `*` group, plus `jooblebot` and
`ShapBot` (`Crawl-delay: 10`, binding that crawler only). No group names Claude. `allowed()`
returns True, certain, on `/oglasi-za-posao`, `?page=2`, `?page=87` and an ad's path.
`Disallow: /?*` refuses the bare root with a query, not the list's pager. The login,
registration, CRM and employer-contact paths are refused, and none of them is read.

**The transport:** `/` and `/serbia-jobs` were read twice each. They return 200 with no `Just a
moment`, `cf_chl` or `challenge`. The two reads of `/` differ by one byte, and those of
`/serbia-jobs` are identical.

**The record**, per `jobs.primary[]` item: `id`, `title`, `companyName`, `location`,
`expirationDate` (`dd.mm.yyyy`) and `url` (`/posao/<slug>/<employer>/<id>`), plus `salary`
when shown. `hotSlot` repeats promoted ads and is not counted. `textAdSnippet`, `jobSummary`
and every application or contact field stay unread.

**The enumeration:** `?page=1..N`, as the page writes it, with N = ⌈`totalPrimaryItems` / 30⌉.
The adapter prints «emitted N, site states M».
