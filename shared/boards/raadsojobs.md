# Board adapter — Raadso Jobs (`raadsojobs.com`, Somaliland): a Hargeisa recruitment firm's job list, WordPress Jobster — **«Showing 0 jobs», 0 emitted, said as such**; the REST collection still publishes 19 expired posts, named, never emitted; adapter `raadsojobs.py`

<!-- verified: 2026-12-10 -->

<!-- hosts: raadsojobs.com -->
<!-- script: raadsojobs.py -->
<!-- countries: SOL -->
<!-- terms-read: unreadable · https://raadsojobs.com/ · 2026-12-15 -->
<!-- route: none · fermé par le propriétaire (Q96, domaine parqué) — owner, Q96, 2026-12-24 · 2026-12-24 -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-07 (#1577): the board's own list `/jobs-list/` states «Showing 0 jobs» and links no job (14:52 UTC). The WordPress REST collection `/wp-json/wp/v2/job` publishes 19 job posts the same minute, the newest «Office Administrator and Personal Assistant» dated 2026-01-23 (Djibouti office): the Jobster theme hides from the list the jobs it holds expired, and that expiry is not a REST field. `raadsojobs.py list` takes the list as the authority on what is open, fills listed jobs from REST (title, date, location, type, description), and names the unlisted: 0 emitted on 2026-12-07, said as such. Locations seen: Hargeisa, Berbera, Gabiley/Mogadishu, Djibouti, Kenya, Zimbabwe — the record's country follows the location. Rules open** · 2026-12-07 -->
<!-- witness: the list's own «Showing N jobs» against the job addresses it links — 0 = 0 on 2026-12-07 14:52 UTC · 2026-12-07 -->

**2026-12-10 (#2164): the domain is parked.** At 08:12:21Z, `https://raadsojobs.com/jobs-list/` answered with
a registrar's parking page (709 bytes) and nothing of the board. `raadsojobs.py` now says «the domain is
parked» and follows none of its links. A domain can be renewed: **to be read again on 2027-01-10** before
anything is decided about the board.

**Shipped 2026-12-07 for #1577.** Measured 14:50–14:58 UTC by the declared
client, `bin/fetch-body.py` then the adapter itself:

```
GET https://raadsojobs.com/jobs-list/                  200 — «Showing 0 jobs», no job link (Jobster theme)
GET https://raadsojobs.com/wp-json/wp/v2/types          200 — `job`, `company`, `candidate` exposed
GET https://raadsojobs.com/wp-json/wp/v2/job?per_page=100   200 — 19 published posts, newest 2026-01-23
raadsojobs.py list   «Showing 0 jobs»; 0 linked, 0 emitted; 19 REST posts the list does not show, named
```

*What it never gives:* the posts the board itself no longer lists, the
`candidate` type (CVs — never read), the `company` type, contacts.

## Before the adapter — the country search that found it

**Found by the Somaliland search of #1383 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 08:49–08:53 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1383; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('raadsojobs.com', '/jobs-list/')   open, certain
GET https://raadsojobs.com/jobs-list/              200 ×2 — «Showing 0 jobs»
```

Zero today is a count, not a closure: the list exists and is empty.

## Withdrawn — owner, Q96, 2026-12-24

**This board is no longer offered, and its script refuses to run** (`WITHDRAWN` in `skills/job-scan/scripts/raadsojobs.py`,
exit 9, no request). No key in `config.yml` reopens it, `terms_acknowledged` included. The owner's rule (#2273):
terms searched for and not found may ship; terms that exist and could not be read are withdrawn until they are read.

Why: the domain is parked (#2164, read 2026-12-15): **declared closed by the owner** (Q96, 2026-12-24).

**What would bring it back:** its terms read in full, filed on this card as `terms-read:` with any result other than
`unreadable`, and then the withdrawal removed from the script in a PR that says so. The code stays as it was.
