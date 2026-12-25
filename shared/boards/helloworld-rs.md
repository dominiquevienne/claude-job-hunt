# Board adapter — HelloWorld.rs (`www.helloworld.rs`, Serbia): the IT board of the Infostud group — **`helloworld_rs.py`, OFF BY DEFAULT: the list to its stated count (179), 30 a page, each card with its deadline**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.helloworld.rs -->
<!-- script: helloworld_rs.py -->
<!-- countries: RS -->
<!-- terms-read: forbids-automation · https://www.helloworld.rs/uslovi-koriscenja · 2026-12-13 -->
<!-- terms: forbids-automation · any automated use of the system · 2026-12-13 -->
<!-- content: measured · **Q56 reading, 2026-12-23: `/oglasi-za-posao/` (200, 17:32:25Z) states «Posao (179 oglasa)»; it and `/stranica/30`, `/stranica/150` hold 30, 30 and 29 cards, 89 distinct ids**; on 2026-12-10 the list stated 166 · 2026-12-23 -->
<!-- witness: the site's own «Posao (179 oglasa)» · 2026-12-23 -->

**What it is:** A Serbian IT board, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The sitemap is a trap**: its 471 entries are all dated 2025-10-23 and none of the 61 live ids is in it. Walk the list.
- **A deactivated advert still carries a `JobPosting`** («Job listing has been deactivated»): read the sentence and `validThrough`.
- The pager is an offset (`/stranica/30`), not a page number.
- Overlap with `infostud-rs` was not measured: never sum before it is. Internships are one category: count them apart.

**Ticket:** #2188 (adapter).

## The adapter (2026-12-23, off by default)

```
python3 skills/job-scan/scripts/helloworld_rs.py list [--pages N] [--limit N]
```

- **The Q56 reading** (pilot's lift of 17:31:43Z, by `bin/fetch-body.py` as Claude-User):
  - rules (17:32:22Z) refuse `/konkurs/`, `/auth/`, `/admin/`… and leave the list open;
  - `/oglasi-za-posao/` (17:32:25Z) states «Posao (179 oglasa)»;
  - `/stranica/30` (17:32:28Z) and `/stranica/150` (17:32:30Z): 30, 30 and 29 cards, 89 distinct ids, the pager offset ending at 150.
  - **The adapter itself was never run live**: it is off, and it is never run with its guard removed.
- **The walk:** `/oglasi-za-posao/`, then `/stranica/30`, `/60`… up to the stated count, an empty page, or `--pages` (default 20). Every run sets the cards read against the stated count. The sitemap is never read. No advert page is opened.
- **The record:** id, address, title, employer, place and mode as printed, deadline (ISO), and country RS. It gets **no country** for «Inostranstvo» (abroad), «(BiH)» or a bare «Remote». On 2026-12-23 the last page was 29 «Remote» cards of foreign employers.
- **Counted apart** (the pilot's ruling of 2026-12-25 on #2188):
  - **past their deadline:** every card on `/oglasi-za-posao/` prints its deadline (read on 2026-12-23), so a card whose deadline is before the read day (UTC) is counted apart and not emitted. A deadline on the read day is still open. **UTC, not Belgrade time, and why it cannot drop a live advert:** Belgrade is always ahead of UTC (+1, +2 in summer), so the UTC day is Belgrade's or the day before. Between local midnight and 01:00 (02:00 in summer) an advert whose last day was yesterday stays open a little longer; it is never dropped early. The run always prints the count, «N past their deadline», a count made from the cards;
  - **non-job notices: not marked by the source.** No card on the list tells a notice from a job advert, so the run says «non-job notices: not marked by the source», never «0».
- **Exits:** 2 a page fails or changed; 6 a card without title, employer or deadline; 7 off by default, a refused rule or address, or `--pages` below 1; 8 unreadable rules.

**Never:** an account, a CV or a job-seeker section, a contact.

## Refused in writing by the publisher

> «bilo koje automatsko korišćenje sistema, kao što je, ali ne ograničavajući se na korišćenje skripti za slanje slika ili video zapisa»

<https://www.helloworld.rs/uslovi-koriscenja>, read 2026-12-13 in a tab (plain HTTP gets an empty application shell), among the examples the terms give of «aktivnosti koja je nedozvoljena ili zabranjena na Servisu» (activity that is not allowed or forbidden on the Service).

Scope: among the examples of activity not allowed or forbidden on the Service; no penalty is stated.

In English: any automated use of the system, such as but not limited to the use of scripts to send images or videos.

Read again on 2026-12-13 with the widened word list (#2273): the first reading had taken the example for the whole clause; «ali ne ograničavajući se na» (but not limited to) makes the example one case of it. No sum of money is named. The rules file names no AI agent as allowed, so nothing more permissive stands against the clause (Q52).

**Off by default** (owner, 2026-12-10, Q46). A tab that Claude drives is automation too. Until the user writes `boards.helloworld-rs.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no request and no tab go to this board, and the scan report names it as not read,
with the clause. With the line it is read in the user's name. The refusal stands either way.
