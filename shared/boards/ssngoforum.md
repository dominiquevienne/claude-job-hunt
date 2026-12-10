# Board adapter — South Sudan NGO Forum, «Job Vacancies» (`comms.southsudanngoforum.org`, South Sudan): NGOs' vacancies on the Forum's Discourse portal, emitted only when the post's text states an open deadline; adapter `ssngoforum.py` (#1811)

<!-- verified: 2026-12-08 -->

<!-- hosts: comms.southsudanngoforum.org -->
<!-- script: ssngoforum.py -->
<!-- countries: SS -->
<!-- terms-read: no-clause · https://comms.southsudanngoforum.org/tos · 2026-12-10 -->
<!-- content: measured · **11 emitted of 125 topics read** — `ssngoforum.py jobs` at 17:51:53–17:56:14Z, topics created since 2026-10-24 (--days 45), 6 list pages: 11 whose text states a deadline from 2026-12-08 to 2026-12-29, 13 past it, **101 stating none in their text** (in an attachment or not at all — openness unknown, not emitted), 0 unreadable. The category holds 15 121 topics since 2018 · 2026-12-08 -->
<!-- witness: `/categories.json`, category `jobs` (id 5), `topic_count: 15121`, `read_restricted: false` · 2026-12-08 -->

**What the adapter reads:** the category's own JSON, `/c/jobs/5.json?page=N`, newest activity
first, and each recent topic's first post, `/t/N.json`. The pinned «Terms and Policies» topic
is skipped.

**What it does not claim:** 81 % of the recent topics give their deadline only in an
attachment (PDF, DOCX), which is not read. Those are counted in every run and never emitted,
because their openness is unknown. The yield is low on purpose: no closed advert is emitted.

**What is never copied:** the post's text, which is the posting NGO's and carries e-mail
addresses. Only its deadline is read, and its length is counted.

**The rules** (2026-12-08): `*` refuses `/admin/`, `/auth/`, `/search`, `/session`, `/my`,
`/g`, `/badges`, the RSS feeds and `api_key` URLs. None is asked. No `Crawl-delay`.
