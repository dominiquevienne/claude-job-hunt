# Board adapter — Newjobs (`www.newjobs.gr`, Greece), a general board on Workable's job-board app: **`newjobs_gr.py` walks the page's own token chain, newest first** — off by default, its terms (§ 10) bind users not to apply software or scripts to the site

<!-- verified: 2026-12-23 -->

<!-- hosts: www.newjobs.gr -->
<!-- script: newjobs_gr.py -->
<!-- countries: GR -->
<!-- terms-read: forbids-automation · https://www.newjobs.gr/terms · 2026-12-10 -->
<!-- terms: forbids-automation · § 10 · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/` (16:41:20Z) carries `totalSize` 9115, 5 jobs and a `nextPageToken`; the page's own next-page GET `/api/v1/jobs?pageToken=…` (16:41:53Z) answered 20 jobs and a new token. `newjobs_gr.py`'s parser reads all 25 offline · 2026-12-23 -->
<!-- witness: the site's own `totalSize` — 9 115 · 2026-12-23 -->

**Opened as an adapter on 2026-12-23 (issue #2247)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»), which answers the issue's «the owner decides» on the ambiguous § 10.

## Refused in writing by the publisher

The terms, § 10, in a sentence about viruses:

> «ή εφαρμόζετε οποιαδήποτε μορφή λογισμικού ή σεναρίων στην Ιστοσελίδα»

In English: users agree not to apply any form of software or scripts to the Website.

<https://www.newjobs.gr/terms>, read 2026-12-10. No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: the clause sits in a sentence about viruses and is ambiguous; § 19.2 grants candidates access for looking for a job. Read as a refusal under the owner's Q48

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.newjobs-gr.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `newjobs_gr.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## The route (2026-12-23, four requests by `bin/fetch-body.py`, 16:41:18–16:41:53Z, under a pause lift from the pilot)

- **Rules** (202 B): `*` refuses `/search*?*`, `/search`, `*/search/$`, `/profile*`; `/api/` is open. `Content-Signal: search=yes, ai-input=yes, ai-train=no`.
- **`/`** is Workable's job-board app. `window.jobBoard.initialState["api/v1/jobs"].data` carries `totalSize` (9 115), the first jobs (5) and a `nextPageToken` (base64 of `{searchAt, offset}`).
- **The app's bundle** (`app.5658f5cd1e22c65a.js` on CloudFront, 16:41:44Z) asks the next page as `method:"GET"` of `/api/v1/jobs?pageToken=<token>`, with a random `searchId` header. The page-2 GET was sent without that header: 200, 20 jobs, a new token.
- **A job** carries id, title, `url` (`/view/<id>/<slug>`, the Greek slug percent-encoded and up to ~700 characters), company, `locations`, `location`, `created`, `updated`, `employmentType`, `workplace`, `isFeatured`, and HTML sections. No contact field.

## The adapter

```
python3 skills/job-scan/scripts/newjobs_gr.py list [--pages N] [--limit N]
```

- **The home page, then the site's own token chain** at 2 s, up to `--pages` (default 25, about 485 jobs; `0` = to the end of the chain, about 456 pages for the whole board). Every run says the jobs read against `totalSize`, and whether the chain ended or the bound stopped it; stopping at our own bound exits 0.
- The address guard refuses anything but `/` and `/api/v1/jobs?pageToken=<token>`; no search is ever asked, and no `searchId` header is sent.
- **The record:** id, address, title, employer, place(s), country (GR when the site says Greece), posted and updated day, employment type, workplace, featured. Descriptions are never emitted (an employer's description can carry personal links). Jobs not `published` are counted, not emitted.
- **Exits:** 2 a page fails or changes shape; 6 a job does not read, or the chain ended short of `totalSize`; 7 off by default, a refused rule, a refused address or `--pages` below 0; 8 unreadable rules.

## The measurement of 2026-12-10

**What it is:** A Greek board, in no card and no issue before. Workable's help pages name it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Page 2 asks for a token (`nextPageToken`): never sent.** One list gives 20 adverts at most; many lists by trade are linked.
- **Two dates disagree**: the same advert is of 2026-11-30 on the list and 2026-05-30 in its `JobPosting`. Keep both, say which is used.
- Its overlap with `workable` (read employer by employer) was not measured.
- Public-sector notices are mixed in. **Non-job notices: not marked by the source** (the pilot's ruling of 2026-12-25 on #2247). The records of `/` and `/api/v1/jobs?pageToken=…`, read on 2026-12-23, carry no field that tells a notice from a job advert. So they are not counted apart, and the run says «non-job notices: not marked by the source», never «0».
- **Not published:** a record whose `state` is not «published» is counted apart and not emitted («N not published»). What such a state means (expired, withdrawn, draft) is not established: said as is.
- **A clause names software and scripts, and is ambiguous** — <https://www.newjobs.gr/terms>, § 10, read on 2026-12-10: users agree not to create viruses «ή εφαρμόζετε οποιαδήποτε μορφή λογισμικού ή σεναρίων στην Ιστοσελίδα» (apply any form of software or scripts to the site). § 19.2 grants candidates access for looking for a job. Quoted, not interpreted: the owner decides. Nothing is asked of the host until then.

**Ticket:** #2247 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
