# Board measurement — Wadifa Public (`www.wadifapublic.ma`, Morocco): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.wadifapublic.ma -->
<!-- script: none -->
<!-- countries: MA -->
<!-- terms-read: unreadable · https://www.wadifapublic.ma/ · 2026-12-11 -->
<!-- content: indeterminate · **one tab `navigate` to `/fr` on 2026-12-10 at 08:28:48 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** A Moroccan site on public-sector recruitment, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2217 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## The terms of use have not been read

Tried on 2026-12-11 (#2273). In a tab the home page sent to a CAPTCHA, and the reading stopped there. Not read is not forbidden: they are to be read before any script.
