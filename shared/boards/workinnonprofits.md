# Board adapter — WorkInNonProfits.ca (`workinnonprofits.ca`, Canada), non-profit jobs: **`workinnonprofits.py` reads the job feed its own pages declare, the newest 50** — off by default, its terms refuse automated access

<!-- verified: 2026-12-23 -->

<!-- hosts: workinnonprofits.ca -->
<!-- script: workinnonprofits.py -->
<!-- countries: CA -->
<!-- terms-read: forbids-automation · https://workinnonprofits.ca/terms · 2026-12-10 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script** (the board is off and the script was never run live): `/dynamic/job_feed_rss2.xml` (2026-12-23 18:21:00Z), the job feed `/jobs/list` declares, carries 50 items posted 18.12 to 23.12, each with employer, location, type and deadline; the parser reads all 50 · 2026-12-23 -->
<!-- witness: the feed states no total; the list stated 216 on 2026-12-10 · 2026-12-23 -->
<!-- terms: forbids-automation · the list of what the user agrees not to do, o) · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of what the user agrees not to do, o):

> «use automated means, including spiders, robots, crawlers, data mining tools, or the like to download data from the Service - unless expressly permitted by WorkInNonProfits.ca»

<https://workinnonprofits.ca/terms>, read 2026-12-10.

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.workinnonprofits.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `workinnonprofits.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the clause. **Opened as an adapter on 2026-12-23 (issue #2223)** under the owner's Q48/Q51 of 2026-12-11 («no board closed without recourse»).

## The route (2026-12-23, three requests by `bin/fetch-body.py`, 18:20:37–18:21:00Z, under a pause lift from the pilot)

- **Rules:** `*` refuses `/email/`, `/account/`, `/share_ping/`, and declares one sitemap (not read). No feed is named there.
- **`/jobs/list?page=1`:** still no row in its HTML. It declares four feeds by `<link rel="alternate">`: jobs and volunteer opportunities, each as RSS2 and Atom.
- **`/dynamic/job_feed_rss2.xml`:** 50 items, the newest (posted 18.12 to 23.12), and no total. Each item has a title, `/jobs/view/<id>/E`, `pubDate`, and a description of Employer, Location, Type (the terms and the pay, as the employer wrote them) and Deadline.
- **The volunteer posts are in their own feed** (`voljob_feed_rss2.xml`), which is never read.

## The adapter

```
python3 skills/job-scan/scripts/workinnonprofits.py list [--limit N]
```

- **One GET of the job feed.** The address guard refuses any other address before sending.
- **Emits each item**, repeats taken out. Posts past their deadline are counted apart. `Type` is emitted as written, as `terms`; no summer or RFP post is filtered by a guess on its words.
- **Every run says the bound:** the feed's newest only, and it states no total. That bound is the feed's structure, so the run exits 0.
- **Exits:** 2 not an RSS feed (a body that declares a DTD is never parsed); 6 an item whose link or deadline does not read (named); 7 off by default, a refused rule or address; 8 unreadable rules.

## What was measured

**What it is:** A Canadian non-profit board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**The recipe.** Open `/jobs/search`, choose the filters, click «find matching jobs», read the cards, follow the pager.

**Traps:**
- Over plain HTTP the list was not in the HTML read. The host declares a feed and a sitemap: the job feed is the route since 2026-12-23.
- **Volunteer jobs have their own search**: only the paid ones are read.
- Calls for proposals (RFP) and summer student posts are types of their own: count them apart.

**Ticket:** #2223 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
