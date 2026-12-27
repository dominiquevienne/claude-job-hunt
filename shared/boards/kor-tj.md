# Board measurement — kor.tj (Tajikistan's national job portal, run by the Agency for Labour and Employment, ALEP): **no route to the host; the agency's and its ministry's sites fail TLS verification** — no adapter

<!-- verified: 2026-12-09 -->

<!-- hosts: www.kor.tj, www.shugl.tj, mehnat.tj -->
<!-- script: none -->
<!-- countries: TJ -->
<!-- terms-read: unreadable · https://www.kor.tj/ · 2026-12-26 -->
<!-- content: indeterminate · **2026-12-09 09:53:56–09:55:11 UTC, two reads per host (`/robots.txt`, then `/`): `www.kor.tj` — «No route to host» (Errno 65) both times; `www.shugl.tj` — certificate expired; `mehnat.tj` — «unable to get local issuer certificate»** — no host answered under verified TLS; TLS never bypassed, no other form of the address composed; one day's reading · 2026-12-09 -->
<!-- witness: none — no page read · 2026-12-09 -->

**Measured 2026-12-09 for Tajikistan's level 3; issue #1922 (blocked: a public employment
service that does not answer).** This is not a declaration that the host is closed.

**The address is the official source's.** The European Training Foundation's *Country Analysis
ALMP Tajikistan* (July 2026, `https://www.etf.europa.eu/sites/default/files/2026-07/Country%20Analysis%20ALMP_Tajikistan_Final_EN.pdf`,
read 09:54:22 UTC, 635 966 B) says ALEP publishes vacancies «on the national job portal
www.kor.tj», and that the agency keeps `www.shugl.tj` for information on its services under
the Ministry of Labour, Migration and Employment (`mehnat.tj`).

**What the source says of the portal:** «periodically updated». Its review found no way to
apply, registration by telephone only, and «only seven CVs … which appear to be test entries».
Its vacancy count is not stated.

**What stays open:** a re-measure of `www.kor.tj`; then, if it answers, an allow-list that
never touches the CV side.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: «No route to host» for our client, and the tab loaded nothing. Not read is not forbidden.

**Second attempt, 2026-12-26** (`bin/fetch-body.py`, Claude-User, hote-libre 0, #2273): the root timed out twice, 08:39:50–08:43:22Z (`URLError: timed out`). The terms are still unread, so the card says `unreadable`. It ships no script, so nothing is withdrawn.
