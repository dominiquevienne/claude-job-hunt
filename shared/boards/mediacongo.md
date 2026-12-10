# Board adapter — Mediacongo, job adverts (`www.mediacongo.net`, DR Congo): shipped as `mediacongo.py` — **74 emitted on 3 pages, newest id 45397, posted 2026-10-14 → 2026-12-09; 18 consultancies emitted and marked**; tenders and classifieds never read

<!-- verified: 2026-12-10 -->

<!-- hosts: www.mediacongo.net -->
<!-- script: mediacongo.py -->
<!-- countries: CD -->
<!-- terms-read: personal-use · https://www.mediacongo.net/conditions_generales.html · 2026-12-10 -->
<!-- content: measured · **`mediacongo.py list`, 2026-12-10 07:59:07–08:01:19Z (one run after the other for the three boards of the 60-day cut), exit 0: 3 pages, 67 distinct, 0 posted more than 60 days ago, 67 emitted.** **`mediacongo.py list`, 2026-12-09 20:54:03–20:54:23Z, exit 0: 3 pages, 74 distinct, newest id 45397, 18 consultancies; set aside: 1 advert pinned inside an HTML comment, 0 short job rows; 74 emitted (#1993 «Done when»: the number set aside is printed).** **`mediacongo.py list`, 2026-12-09 18:19:35–18:19:56Z, exit 0: `emplois.html` and `emplois-search--tri-offres_recentes-page-2/3.html`, 3 pages read, 0 unread; 74 distinct adverts `emploi-societe-<id>_…html`, newest id 45397, posted 2026-10-14 → 2026-12-09; 18 titled as a consultancy; 74 emitted.** Earlier measurement (#1993): `/` 200, 73 541 B, 16:07:13Z; `/emplois.html` 200, 63 344 B, 16:07:50Z, Claude-User, no challenge marker, no JSON-LD · 2026-12-10 -->
<!-- witness: none — the site states no total; the pager writes pages 1–3 · 2026-12-10 -->

**What it is:** a Congolese news and classifieds site. Its root links `emplois.html` (jobs) and,
separately, `appels.html` (calls for tenders) and the classifieds. **Only the job table is read.**

**The rules:** Claude-User and ClaudeBot both fall under `*`, which allows the root,
`emplois.html`, the pager and the adverts. Each was checked by `allowed()` on the exact path.

**The route:** `emplois.html`, then `emplois-search--tri-offres_recentes-page-N.html` as the
pages write it (1–3 on 2026-12-09; the pager's page 1 is `emplois.html` again). The walk stops at
the highest page named or at a page that adds no new id. Each row gives the title, the reference
«OEM<id>», the organisation, the place and «Publiée» (DD.MM.YYYY).

**A pin, commented out.** The first page carries an old advert (id 34626, a 2025 posting, «PEJAB
recrute un expert en Suivi-Evaluation») **inside an HTML comment** (`<!--- ici---- … --- end
ici--->`). It is not shown on the page, so it is not read. HTML comments are removed before
parsing.

**Dates:** the advert page states only «Publiée le DD/MM/YYYY», checked on the oldest row
(id 44932, 2026-10-14). **No deadline is written**, so the record carries `posted` only, and an advert
posted more than `--max-age` days ago (60 by default) is counted apart and not emitted. There was none on 2026-12-10.

**Consultancies** («Consultant individuel chargé de…») are emitted, and `kind` says what the title
says: `consultancy` when the title names a consultant or a consultancy, else null. On 2026-12-09
that was 18 of 74.

**The record:** id, reference, title, organisation, place, posted day, URL. No advert page is
opened.
