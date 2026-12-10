# Board measurement — KPSS Digital, Kadro Bulucu (`kpss.digital`, Turkey): an aggregator of public-recruitment notices — **«68 açık ilan» and «77 ilan listeleniyor» on the same page, 40 in its HTML**

<!-- verified: 2026-12-10 -->

<!-- hosts: kpss.digital -->
<!-- script: none -->
<!-- countries: TR -->
<!-- content: measured · **`/kadro-bulucu/` (200, 07:22:01 UTC) states 68 open notices («68 açık ilan», 16.765 posts) and 77 listed, and carries 40 notice links in its HTML** · 2026-12-10 -->
<!-- witness: two figures on one page, 68 open and 77 listed; the difference was not explained · 2026-12-10 -->

**What it is:** A site preparing for the Turkish civil-service exam. Each notice names its source, for instance «Kaynak: Kamu İlan Portalı». The official portal refuses us by country (`kamuilan.sbb.gov.tr`, 403, 07:19:47 UTC).

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **A notice recruits for several posts**: one row per notice, with the number of posts as a field.
- Corrections, cancellations and closed notices are mixed in: count them apart.
- No `JobPosting`. The source named on the notice is kept as provenance.
- The 40 of the HTML are not the 77: how the rest is loaded is not established.

**Ticket:** #2127 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
