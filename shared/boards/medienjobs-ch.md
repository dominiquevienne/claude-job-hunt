# Board adapter — medienjobs.ch (`medienjobs.ch`, Switzerland): media and marketing jobs — **128 adverts in its sitemap, read one by one; off by default, the terms forbid bots**

<!-- verified: 2026-12-14 -->

<!-- hosts: medienjobs.ch, www.medienjobs.ch -->
<!-- script: medienjobs_ch.py -->
<!-- countries: CH -->
<!-- terms-read: forbids-automation · https://medienjobs.ch/service/agb/ · 2026-12-13 -->
<!-- terms: forbids-automation · point 5: bots · 2026-12-13 -->
<!-- content: measured · **`medienjobs_ch.py list --site medienjobs --max-ads 3`, 2026-12-14 10:24 UTC, exit 0: 127 adverts in the sitemap (the pattern then lost a slug with an underscore, since fixed: 128), 3 opened, 3 emitted** · 2026-12-14 -->
<!-- witness: the sitemap's 140 against at most 147 by the pager; no total is stated · 2026-12-10 -->

**What it is:** A Swiss media board, in no card and no issue before. Same operator as ictjobs.ch.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **On page 2 the links carry `?pg=2`**: strip it before comparing, or every advert looks new.
- Dates on the list are relative («vor 5 Stunden»); `JobPosting` gives `datePosted` and `validThrough`.
- Internships and traineeships are separate types: count them apart.

**Stopped on 2026-12-10: the terms of use.** Read that day at `https://medienjobs.ch/service/agb/`, point 5. Copying content for reuse, «von Hand oder durch Programme (Bots)», is not allowed without express permission, and the operator reserves the right to bill for it. Our reading (`shared/reading-terms.md`): the clause names programs, so it binds the sweep itself. No adapter is delivered and nothing more is asked of this host until the project's owner decides.

**Ticket:** #2202 (adapter), shipped 2026-12-14 as `medienjobs_ch.py --site medienjobs`, **switched off**.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56, «1. oui»):** on a site that forbids robots in
writing, a few pages may be read once to write an adapter that ships off. The pilot lifted both twins from the development
pause and paused them again after the reading. Sixteen requests for the two sites, all as Claude-User, no list page: on each,
`robots.txt`, `post-sitemap.xml`, two adverts for the fixtures (one internship, `INTERN`), then the live run (the sitemap and three adverts). For that run the script
read a throwaway `config.yml` in the scratchpad that wrote `terms_acknowledged: true` for the two boards; it was deleted
after, and the user's own config holds no such line.

**The route:** `post-sitemap.xml`, a WordPress sitemap in CDATA whose addresses are the adverts (`/<category>/<slug>/`), then
each advert's `JobPosting` (after a `BlogPosting` graph): `datePosted`, `validThrough`, employer, place, and `INTERN` for an
internship (`training`). The run opens the newest `lastmod` first, 40 by default; the rules ask for no delay, so `--full`
reads the site in a few minutes. **A slug may carry an underscore**: a pattern without it lost one advert in 128 on
medienjobs.ch. One script serves both sites, and each waits for its own line: `boards.medienjobs-ch.terms_acknowledged: true`
does not open the twin.

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «Das Kopieren von Inhalten zur direkten oder indirekten Wiederverwendung von Hand oder durch Programme (Bots) ist ohne ausdrückliche Genehmigung nicht erlaubt.»

<https://medienjobs.ch/service/agb/>, read 2026-12-13 by `bin/fetch-body.py`, the same text as on 2026-12-10.

In English: copying content for direct or indirect reuse, by hand or by programs (bots), is not allowed without express permission.

The same point 5 reserves the right to invoice lost subscription fees and the technical operator's costs (IP traffic, network analysis, administration), and names no sum.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.medienjobs-ch.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
