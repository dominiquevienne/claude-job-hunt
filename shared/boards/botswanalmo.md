# Board measurement — Botswana Labour Market Observatory (`botswanalmo.org.bw`, Botswana): the public employment exchange — it answers, but no page we read links its vacancies (#1926)

<!-- verified: 2026-12-09 -->

<!-- hosts: botswanalmo.org.bw -->
<!-- script: none -->
<!-- countries: BW -->
<!-- terms-read: none-found · https://botswanalmo.org.bw/ · 2026-12-13 -->
<!-- content: indeterminate · **6 reads, 6 answers (200), 0 links to a list of vacancies**: the rules, `/`, `/node/22` «Labour Exchange», `/node/125` «Job Vacancy Reports» (2018 statistical reports, not adverts), `/node/135` «Jobseekers», `/rss.xml` (2 items), all 2026-12-09 10:48–10:50Z; the site says unregistered visitors «can only view the advertised jobs», and no address for them was read. None composed · 2026-12-09 -->
<!-- content: measured · **a real tab, 2026-12-09 13:14:54–13:15:30 UTC (`navigate` only, 10 s apart, no challenge, bound 0): `/` (77 links), `/node/22` and `/node/135`, the site's own menu read on each — every job-ish link is `/jobseeker/register`, `/employer/register` or `/user/register`; the content of `/node/22` links only Home and About; `/node/135` is empty** — the tab sees what the declared client saw: no menu leads to the «advertised jobs» · 2026-12-09 -->
<!-- witness: none read · 2026-12-09 -->

**Why this board:** it is Botswana's public employment service. gov.bw says the former DPSM
unemployed database is now integrated with the Labour Market Observatory (LMO), and that job
seekers register through its module. The Botswana page did not name it.

**Rules, 2026-12-09 10:48:20Z:** `/robots.txt` 200, Drupal's stock file. It writes
**`Crawl-delay: 10`** under `*` and refuses `/admin/`, `/search/`, `/user/login/` and the
like. Nothing on the pages read is refused.

**What was read, one read each, declared client (`bin/fetch-body.py`):**
- `/` and `/node/22` «Labour Exchange»: employers post vacancies free of charge, and
  «job-seekers not registered can only view the advertised jobs». **No link to those jobs**:
  every job link is `/jobseeker/register` or `/employer/register`.
- `/node/125` «Job Vacancy Reports»: quarterly statistical reports for 2018 (for example
  1 289 jobs advertised in newspapers in April–June 2018), as PDFs. Not adverts.
- `/node/135` «Jobseekers»: an empty page apart from its registration link.
- `/rss.xml`: two items, «Labour Exchange» and «About LMIS».

**So the vacancies' address is not established by our tool, and none was composed.** What
remains (#1926): ONE tab, `navigate` only, to see whether a menu shows a list the
server-rendered pages do not. If one shows, its address is confronted with the rules before any
adapter. If none shows without an account, the pilot decides.

## The tab of 2026-12-09 (#1926)

One tab in the user's Chrome, `navigate` only, 10 s between pages, stopped before any form:
**no challenge, and no list.** The home page's 77 links name the vacancies only through
registration (`/jobseeker/register`, `/employer/register`, `/user/register`); «Labour Exchange»
(`/node/22`) links Home and About in its content; «Jobseekers» (`/node/135`) is empty. The
login form on the home page is a Drupal form with an antibot key — not touched. **What this
says is what our tab did not find**: «can only view the advertised jobs» names a view that no
page of the menu links to; whether it exists behind the registration is not read, and is not
to be read (no account is created).

**Status (pilot, 2026-12-09): `blocked`** — a public employment service whose every job link
leads to registration, in the class validated by the owner (18.09, 06.10: a public employment
service we cannot reach). **The host is NOT declared closed**: that needs the owner, and nothing
here asks for it. A re-read is due if the site gains a public list.

## What the terms of use say

Read on 2026-12-13: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page. Nothing was found to quote; this is not a permission.
