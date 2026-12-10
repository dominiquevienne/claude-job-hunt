# Board adapter — Le Journal des Palaces (`www.journaldespalaces.com`, France): luxury-hotel jobs — **2 019 emitted from its RSS feed, the site states 2 167**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.journaldespalaces.com -->
<!-- script: journal_palaces.py -->
<!-- countries: FR BL CH PF MC CA LU US SN -->
<!-- terms-read: personal-use · https://www.journaldespalaces.com/mentions-legales-du-journal-des-palaces.html · 2026-12-10 -->
<!-- content: measured · **`journal_palaces.py list`, 2026-12-10 13:08 UTC, exit 0: 2 086 distinct offers in the feed, 67 posted more than 60 days before and set aside, 2 019 emitted** · 2026-12-10 -->
<!-- witness: the career page's own 2 167 · 2026-12-10 -->

**What it is:** A trade paper of the luxury-hotel world with a jobs section, in no card and no issue before. Issue #2182.

**The route is the board's RSS feed**, which its career pages link to: `/carriere/feed/rss.xml`. One request gives every offer of the feed, with the title, contract, employer, town, country and posting date. The list by date shows 99. A second request reads the stated total.

**The feed holds 81 offers fewer than the site states.** Why is not established.

**Dates.** The feed has no closing date, and the one on the offer's page is not credible (2028-02-03 on an offer of 2026-12-09). So an offer posted more than 60 days ago is set aside (`--max-age`).

**The country is the offer's**: 1 847 of the 2 019 in France, then Saint-Barthélemy, Switzerland, French Polynesia, Monaco and a few others.

**Internships and apprenticeships** (382) are emitted with `training: true` and counted. **Never emitted:** any text of the offer; the feed carries neither text nor contact.

**`robots.txt` refuses `ClaudeBot` by name** and leaves `Claude-User`, under which the adapter asks, to `*`. Its comments set content signals: search allowed, AI training refused.

**What the terms say.** Read on 2026-12-10 at `www.journaldespalaces.com/mentions-legales-du-journal-des-palaces.html`: nothing about robots. They forbid reproducing or distributing the protected content without agreement. Read as a clause on copying: the site itself publishes this feed, and the row carries facts and the offer's address.
