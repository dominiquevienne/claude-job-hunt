# Board measurement — CareerBeacon (`www.careerbeacon.com`, Canada): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.careerbeacon.com -->
<!-- script: none -->
<!-- countries: CA -->
<!-- terms-read: unreadable · https://www.careerbeacon.com/ · 2026-12-10 -->
<!-- content: indeterminate · **one tab `navigate` to `/` on 2026-12-10 at 08:28:52 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**The terms were not read**, 2026-12-10 at 18:28Z: 403 to our client; in a tab, a Cloudflare challenge. Nothing was clicked. Read them before any script.

**What it is:** A Canadian private board. Job Bank's card names it as a source; it had no card of its own.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2227 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
