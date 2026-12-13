# Board measurement — ictjobs.ch (`ictjobs.ch`, Switzerland): IT jobs — **193 entries in its sitemap, 10 pages of 21, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: ictjobs.ch, www.ictjobs.ch -->
<!-- script: none -->
<!-- countries: CH -->
<!-- terms-read: forbids-automation · https://ictjobs.ch/service/agb/ · 2026-12-13 -->
<!-- terms: forbids-automation · point 5: bots · 2026-12-13 -->
<!-- content: measured · **the home page (200, 08:12:28 UTC) gives 21 adverts and `/page/2/` 21 others, none in common; the pager ends at 10; `post-sitemap.xml` holds 193 addresses** · 2026-12-10 -->
<!-- witness: the sitemap's 193 against at most 210 by the pager; no total is stated · 2026-12-10 -->

**What it is:** A Swiss IT board, in no card and no issue before. Same operator and same build as medienjobs.ch: one adapter may serve both.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **On page 2 the links carry `?pg=2`**: strip it before comparing.
- No advert page was read here: the dates are established on its sister only.

**Stopped on 2026-12-10: the terms of use.** Read that day at `https://ictjobs.ch/service/agb/`, point 5. Copying content for reuse, «von Hand oder durch Programme („Bots“)», is not allowed without express permission, and the operator reserves the right to bill for it. Our reading (`shared/reading-terms.md`): the clause names programs, so it binds the sweep itself. No adapter is delivered and nothing more is asked of this host until the project's owner decides.

**Ticket:** #2203 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «Das Kopieren von Inhalten zur direkten oder indirekten Wiederverwendung von Hand oder durch Programme („Bots“) ist ohne ausdrückliche Genehmigung nicht erlaubt.»

<https://ictjobs.ch/service/agb/>, read 2026-12-13 by `bin/fetch-body.py`, the same text as on 2026-12-10.

In English: copying content for direct or indirect reuse, by hand or by programs (bots), is not allowed without express permission.

The same point 5 reserves the right to invoice lost subscription fees and the technical operator's costs (IP traffic, network analysis, administration), and names no sum.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.ictjobs-ch.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
