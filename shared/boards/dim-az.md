# Board adapter — DİM, civil service competitions (`exidmet.dim.gov.az`, Azerbaijan): the vacant posts of State bodies put to competition by the State Examination Centre — **10 campaigns listed on 2026-12-21, none with intake open; the two newest read whole, 14 posts**

<!-- verified: 2026-12-21 -->

<!-- hosts: exidmet.dim.gov.az -->
<!-- script: dim_az.py -->
<!-- countries: AZ -->
<!-- terms-read: none-found · https://www.dim.gov.az/az · 2026-12-21 -->
<!-- content: measured · **`dim_az.py list`, 2026-12-21 04:13:28Z: 10 campaigns listed, 0 with intake open, 0 posts emitted, exit 0; `dim_az.py list --closed --campaigns 2`, 04:13:34Z: campaigns 613 (A) and 614 (B), announced 2026-12-01, intake ended 2026-12-15, 14 posts, all of the State Reserves Agency, 0 unreadable** · 2026-12-21 -->
<!-- witness: none — the campaign pages count posts per body («4 vəzifə üzrə 4 yer»), not overall · 2026-12-21 -->

**What it is:** the State Examination Centre (Dövlət İmtahan Mərkəzi, DİM) runs the competitions for entry into Azerbaijan's civil service. The «Dövlət qulluğuna qəbul» page on `www.dim.gov.az` links the announcements on `exidmet.dim.gov.az`. Interviews are open only to holders of a valid civil service certificate (DİM's test), to people with ten years in the listed posts, or to doctors of science. Added by issue #2659, during the pilot's national pass of 2026-12-21.

**Rules** (2026-12-21): `www.dim.gov.az/robots.txt` is `User-agent: *` / `Disallow:` (empty), open and certain. `exidmet.dim.gov.az/robots.txt` answers 404, so no rules, certain. No `Crawl-delay`.

**Terms:** none found. The root of `www.dim.gov.az` links no terms or privacy page.

## The adapter

- **The route:** `/dqq/Elan/MsbElanlar` lists the campaigns, newest first, two at a time (types A and B). Each block states:
  - the announcement day («1 dekabr 2026-cı il tarixdə elan edilmiş»);
  - the end of document intake («Sənəd qəbulu 15 dekabr 2026-cı il tarixində başa çatmışdır»);
  - the link to its posts, `/dqq/Elan/MsbMshElanList?ElanID=N`.
- **Open** means the intake end day is today or later, in Baku time. Only open campaigns are read. `--closed` reads the newest ones whatever their state (cap `--campaigns`, 4).
- **Not yet seen:** the wording of an intake still running has not been seen. The adapter reads the date after «Sənəd qəbulu», whatever the verb. A block where no date reads is counted as unreadable, and the run exits 6.
- **A post** sits under its State body («1. Dövlət Ehtiyatları Agentliyi (4 vəzifə üzrə 4 yer)»). It gives the body, department, sector and post, then «(1 yer)», and the address of its details. One row per post:
  - the title is the whole line;
  - the employer is the body;
  - the tags are the campaign type and the number of places;
  - `posted` is the announcement day and `closes` is the intake end day.
- **Never read:** the registration form, the account, the reports, the details pages.

**Tests:** `tests/test_dim_az.py`, offline.
