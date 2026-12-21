# Board adapter — Collegenp, job vacancies (`www.collegenp.com/vacancy`, Nepal): the vacancy notices of Nepal's public sector, republished by an education portal — **80 notices read on 2026-12-21 in 2 pages, 309 pages in the pager; off by default, the terms name scraping**

<!-- verified: 2026-12-21 -->

<!-- hosts: www.collegenp.com -->
<!-- script: collegenp.py -->
<!-- countries: NP -->
<!-- terms-read: forbids-automation · https://www.collegenp.com/terms-and-conditions · 2026-12-21 -->
<!-- terms: forbids-automation · You must not · 2026-12-21 -->
<!-- content: measured · **one reading under Q56 by `bin/fetch-body.py`, 2026-12-21 03:00:30–03:01:20Z: `/vacancy` (5 lead cards and 35 list items) and `/vacancy?page=2` (40 list items) gave 80 notices, none in common, every title and day read; a deadline stated on 77 of 80, its weekday agreeing with its date on all 77; the pager runs to 309** · 2026-12-21 -->
<!-- witness: none — the list states no total; the pager counts pages · 2026-12-21 -->

**What it is:** the vacancy section of Collegenp, a Nepali education portal. It republishes the notices of municipalities and rural municipalities, schools, hospitals, the provincial public service commissions (Koshi, Bagmati), the army and the police, with the deadline each notice sets. Added by issue #2648, during the pilot's national pass of 2026-12-21. The host was attested by the result addresses of a search for the Public Service Commission's notices.

**Rules** (`/robots.txt`, 03:00:30Z): `User-agent: *` / `Disallow:` (empty), so open and certain. No `Crawl-delay`.

## Refused in writing by the publisher

> «interfere with the Website’s security or operation (including introducing malware, abusive automated requests, or harmful scraping)»

<https://www.collegenp.com/terms-and-conditions>, under «You must not», last updated June 6, 2026, read 2026-12-21 by `bin/fetch-body.py`.

**The clause qualifies the scraping it forbids** («abusive», «harmful»). It names scraping all the same, and `shared/reading-terms.md` reads any clause naming scraping as `forbids-automation`.

The same terms also say: «You may not: copy, reproduce, republish, or redistribute substantial parts of our content without written permission». The adapter keeps the title, the day and the deadline only. No sum of money and no clause on AI.

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.collegenp.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.

## The adapter

**Written from one reading, under the owner's decision of 2026-12-14 (Q56).** Six requests, all as Claude-User: `robots.txt`, `/`, `/terms-and-conditions`, `/disclaimer`, `/vacancy` and `/vacancy?page=2`.

- **The route:** `/vacancy`, then `/vacancy?page=N`, newest first.
  - Page 1 opens with five «lead» cards (`nl-card`) above its list. Every page holds list items (`news-list-item`), 40 a page.
  - The sidebar «Most read» repeats older notices and is not read.
- **A notice gives** its title, the day posted, and usually the deadline («Application deadline: Friday, Jan 1, 2027»). The deadline is kept only when its weekday agrees with its date.
- **What is set aside:**
  - a notice whose deadline has passed (Nepal time);
  - one without a deadline, once posted more than `--max-age` days ago (60).
- **The walk stops** at the page cap (10), at a page with no notice, or at a page whose every notice is older than `--max-age`.
- **The employer is only in the title**, so none is emitted. No notice page is opened.

**Tests:** `tests/test_collegenp.py`, offline.
