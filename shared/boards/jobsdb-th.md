# Board measurement — JobsDB Thailand (`th.jobsdb.com`, Thailand): **our client gets a challenge page (403), and a real tab shows it too**: no route

<!-- verified: 2026-12-10 -->

<!-- hosts: th.jobsdb.com -->
<!-- script: none -->
<!-- countries: TH -->
<!-- terms-read: forbids-automation · https://th.jobsdb.com/th/terms · 2026-12-12 -->
<!-- terms: forbids-automation · § 7 ง · 2026-12-12 -->
<!-- content: indeterminate · **one tab `navigate` to `/jobs/in-Bangkok` on 2026-12-10 at 08:25:25 UTC showed a challenge at first look («Un instant…»); our client had been answered 403 by the same kind of page: 0 adverts read, stopped there, nothing clicked** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->

**What it is:** SEEK's board for Thailand, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Q40, decided.** The owner answered on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab
displays **without a visible challenge**; if it shows one, stop and click nothing. This one showed it.

**Traps:**
- A challenge that shows is a stop: never clicked, never waited out.
- A later dated re-read may differ: one `navigate`, then the title, nothing more.

**Ticket:** #2230 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

The publisher refuses automated access in its «ข้อกำหนดและเงื่อนไข», § 7 ง:

> «ห้ามใช้เครื่องมือทำเหมืองข้อมูล (Data Mining) โรบอต โปรแกรมจับภาพหน้าจออัตโนมัติ (Screen Scraping) หรือเครื่องมือรวบรวม ดึงข้อมูล หรือเผยแพร่ข้อมูลอัตโนมัติอื่น ๆ ที่คล้ายกันกับเว็บไซต์และแอปพลิเคชันของเรา»

In English: do not use data mining tools, robots, automated screen scraping, or other similar automated tools that gather, extract or publish data on our websites and applications.

<https://th.jobsdb.com/th/terms>, read 2026-12-12 in a tab. No sum of money is named.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.jobsdb-th.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273, #2230).
