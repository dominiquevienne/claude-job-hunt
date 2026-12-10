# Board adapter — SUK, konkursi u državnoj upravi (`www.suk.gov.rs`, Serbia): the State's civil-service competitions, shipped as `suk_rs.py` — **20 open among the 110 newest of 4 332: 16 emitted, 4 internal set apart, each with its posting and closing dates**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.suk.gov.rs -->
<!-- script: suk_rs.py -->
<!-- countries: RS -->
<!-- terms-read: personal-use · https://www.suk.gov.rs/ · 2026-12-10 -->
<!-- content: measured · **`suk_rs.py list`, 2026-12-10 19:25:25–19:26:57Z, exit 0: 110 distinct competitions read over 11 pages, newest first; 90 closed, 4 internal, 16 emitted.** Earlier measurement, a real tab, 08:27:57Z: 20 competitions still open on pages 1 and 2, none on page 3 · 2026-12-10 -->
<!-- witness: the 20 open rows of the tab against 16 emitted + 4 internal, equal; the 4 332 the site states is mostly an archive and is not reached · 2026-12-10 -->

**What it is:** the Serbian government's human-resources service (Služba za upravljanje kadrovima),
which publishes the competitions of the State administration.

**The terms**, read on 2026-12-10 at 19:01Z: no terms page; the footer puts the site under Creative
Commons BY-NC-ND 3.0 (RS): no commercial use, no derivative work. No robot is named. Read for one
user's own search; the facts and the link are kept, not the text of the advert.

**The rules:** no `robots.txt` (404). 3 s between requests is ours.

**The route:** `/konkursi/170` serves an empty table. Its script fills it by a POST to
`/get-applications` on the same host, with the form's filters and a page number. The adapter sends the
same fields; no token, cookie or header of the page is taken up, and none is needed. It reads back to
the postings of 60 days ago, then opens the page of each competition still open.

**Two observations on the anti-bot script, both of 2026-12-10:**

- in a real tab at 19:18Z, the page loads an anti-bot script (`/TSPD/`) and a reCAPTCHA; no challenge was
  shown;
- our client, as Claude-User, met no challenge: 11 answers from 19:20:16Z to 19:22:46Z, then the run
  above and one page at 19:27:05Z. `/TSPD/` is in none of the 11 bodies kept. The reCAPTCHA of the
  pages it received has its place in the contact form.

So the adapter reads while it is served the list. **If an answer is a challenge, a refusal or anything
else than the list, the run stops at once and says so**: no second try, no other name, never a zero.

**Traps:**

- **The site's own «active» filter drops the competitions that close today**: 8 rows with it, 20 rows
  still open without it. It is not used.
- **Internal competitions** («Интерни конкурс») are for people the State already employs. Only the
  competition's page says so. They are set apart and counted; `--internal` emits them.
- **Bodies outside the administration** (a court, the audit institution) name no post and no place in
  the fields: 2 of the 16. `title` and `place` are None, and the page has the text.
- The rank can be followed by the name of the sector, after a run of spaces; it is cut off.
- The free text can name a person with a telephone. None of it is emitted.

**Never:** an account, a CV or a job-seeker section, a contact.
