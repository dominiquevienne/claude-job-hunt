# Board measurement — KenyaJob (`www.kenyajob.com`, Kenya): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: www.kenyajob.com -->
<!-- script: none -->
<!-- countries: KE -->
<!-- terms-read: forbids-automation · https://www.kenyajob.com/terms-conditions-use · 2026-12-11 -->
<!-- content: indeterminate · **one tab `navigate` to `/` on 2026-12-10 at 08:28:47 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** A Kenyan board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2212 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header, in a tab: the paragraphs that forbid or limit something, not every line.

§ 3, «Conduct Rules», what a registered applicant undertakes:

> «Not to use bots or alike»

The text also allows viewing only, and forbids extracting the databases of the site. It does not say whether § 3 binds a
reader without an account, so it is read strictly, as for the other sites of the same publisher. An adapter for this board would ship off by default, like
every board refused in writing (`shared/setup.md` 5j; #2212).
