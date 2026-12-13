# Board measurement — HelloWorld.rs (`www.helloworld.rs`, Serbia): the IT board of the Infostud group — **166 adverts stated, 30 a page, plain HTTP; its sitemap is a year old**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.helloworld.rs -->
<!-- script: none -->
<!-- countries: RS -->
<!-- terms-read: forbids-automation · https://www.helloworld.rs/uslovi-koriscenja · 2026-12-13 -->
<!-- terms: forbids-automation · any automated use of the system · 2026-12-13 -->
<!-- content: measured · **`/oglasi-za-posao/` (200, 08:21:55 UTC) states «Posao (166 oglasa)»; the first page holds 31 ids and the next, by its own pager, 30 others, none in common** · 2026-12-10 -->
<!-- witness: the site's own 166 · 2026-12-10 -->

**What it is:** A Serbian IT board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap is a trap**: its 471 entries are all dated 2025-10-23 and none of the 61 live ids is in it. Walk the list.
- **A deactivated advert still carries a `JobPosting`** («Job listing has been deactivated»): read the sentence and `validThrough`.
- The pager is an offset (`/stranica/30`), not a page number.
- Overlap with `infostud-rs` was not measured: never sum before it is. Internships are one category: count them apart.

**Ticket:** #2188 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «bilo koje automatsko korišćenje sistema, kao što je, ali ne ograničavajući se na korišćenje skripti za slanje slika ili video zapisa»

<https://www.helloworld.rs/uslovi-koriscenja>, read 2026-12-13 in a tab (plain HTTP gets an empty application shell), among the examples the terms give of «aktivnosti koja je nedozvoljena ili zabranjena na Servisu» (activity that is not allowed or forbidden on the Service).

In English: any automated use of the system, such as but not limited to the use of scripts to send images or videos.

Read again on 2026-12-13 with the widened word list (#2273): the first reading had taken the example for the whole clause; «ali ne ograničavajući se na» (but not limited to) makes the example one case of it. No sum of money is named. The rules file names no AI agent as allowed, so nothing more permissive stands against the clause (Q52).

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.helloworld-rs.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
