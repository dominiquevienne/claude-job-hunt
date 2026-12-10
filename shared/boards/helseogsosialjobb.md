# Board adapter — Helse- og sosialjobb (`helseogsosialjobb.no`, Norway): shipped as `helseogsosialjobb.py` — **133 of its 148 adverts are NAV's, emitted and named; the other 15 do not say where they come from, and 12 of them are recent enough to emit**

<!-- verified: 2026-12-10 -->

<!-- hosts: helseogsosialjobb.no -->
<!-- script: helseogsosialjobb.py -->
<!-- countries: NO -->
<!-- terms-read: none-found · https://helseogsosialjobb.no/annonser · 2026-12-10 -->
<!-- content: measured · **`helseogsosialjobb.py list`, 2026-12-10 08:30:29–08:35:29Z, exit 0: the jobs sitemap names 148 adverts; 148 read, 0 unread; 12 emitted without NAV's, 133 open adverts carrying NAV's identifier (emitted by default since that run), 3 with no closing date and older than 60 days, 0 past their closing date.** Nulls on the 12: `place`, `closes` and `origin` on all 12 (their pages write none of the three) · 2026-12-10 -->
<!-- witness: the board states no total; its pager goes to 15 pages of 10, which fits the sitemap's 148 · 2026-12-10 -->

**What it is:** a Norwegian sector board on the CareerEye platform, which runs other sector boards too
(Legestillinger, Ingeniørstillinger…).

**The rules:** the group `*` refuses `/preview/` alone. We present ourselves as Claude-User. 2 s between
requests.

**The route:** the declared sitemap names a jobs sitemap, which names every advert. Each is opened once: 150
requests, about five minutes.

**It is NAV's stock, not a second one.** 133 of the 148 adverts carry a `JobPosting` whose `identifier` reads
`NAV-NO-<n>-<uuid>`. 131 of those 133 uuids stood in NAV's own sitemap, read at 08:38:05Z the same day. They are
emitted with `origin: "nav"` and `nav_uuid`, the key `arbeidsplassen.py` gives its own rows, so a sweep that reads
both can match them. NAV's terms, read on 2026-12-10, forbid robots without its written consent, and this board
must not drop an advert on the belief that it is read there. `--without-nav` sets them aside, counted.

**The other 15** are staffing agencies' adverts (Dedicare 13, Dignus Medical 1, Vacant Helse 1). Their page has
no `JobPosting`, no place, no closing date and no identifier. They are read from the «Om stillingen» block:
title, employer, date, contract. With no closing date, one older than `--max-age` days (60 by default, strict)
is counted and not emitted.

**The record:** id, title, URL, employer, place(s), contract, the day it was posted, `closes`, `origin`,
`nav_uuid`. The advert's text is never emitted: it ends with contact persons and their telephones.

**Not established:** whether NAV holds those 15 too. `origin` is null on them, never «board».
