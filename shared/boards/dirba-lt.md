# Board adapter — Dirba.lt (`www.dirba.lt`, Lithuania): a general board — **`dirba_lt.py`, OFF BY DEFAULT, under Claude-User only: the job list to the end of its pager, 60 adverts a page, 17 pages**

<!-- verified: 2026-12-23 -->

<!-- hosts: www.dirba.lt -->
<!-- script: dirba_lt.py -->
<!-- countries: LT -->
<!-- terms-read: forbids-automation · https://www.dirba.lt/naudojimosi-taisykles · 2026-12-23 -->
<!-- terms: forbids-automation · use of the Portal by automated means · 2026-12-23 -->
<!-- content: measured · **Q56 reading, 2026-12-23: `/siulo-darba` (200, 18:30:26Z) and `/siulo-darba/p,2` (200, 18:30:56Z) hold 60 adverts each, 0 in common, each matching its own ItemList of 60; the pager names 17 pages** · 2026-12-23 -->
<!-- witness: none: no total is stated; each page's ItemList states 60, and the pager 17 pages · 2026-12-23 -->

**What it is:** A Lithuanian general board, «Siūlo darbą» (job offers): every trade, mostly Kaunas, Vilnius and Klaipėda, with a few placements abroad (Belgium, Sweden, Norway on 2026-12-23).

**`dirba_lt.py list [--pages N] [--limit N]`** reads `/siulo-darba`, then `/siulo-darba/p,2`, `p,3`… It stops at the first of: no `rel="next"`, a page with no card it had not read, or `--pages` (25 by default). **The site states no total.** Each run prints what it read against the pager's last page, and checks every page against that page's own JSON-LD `ItemList` (`numberOfItems`); a card the list names and the page lacks makes the run partial (exit 6).

**The record** (from the card; no advert page is opened):
- id, address `https://www.dirba.lt/<slug>-<id>.html`, title;
- employer (**null for a private poster**: 9 and 19 of the 60 cards on the two pages read);
- place, salary and contract type, each as printed;
- the age as printed («Prieš 1 d.», «Prieš 2 sav.»): **the card gives no date**, and none is invented;
- the VIP level of a paid card;
- country LT, or null for a place abroad («Belgija», «Švedija»…).

A card with no advert link, title or place is counted and makes the run partial.

**The rules** (`robots.txt`, read 2026-12-23 18:30:01Z, Cloudflare-managed): **`ClaudeBot` is refused by name** (`Disallow: /`), with `anthropic-ai`, `Claude-Web` and the training crawlers. **`Claude-User` is not named**, so it falls to the `*` group: `Allow: /`, with `Content-Signal: search=yes,ai-train=no,use=reference` (no signal for `ai-input`). A refusal named for ClaudeBot does not bind Claude-User (07.09). **So the script asks the guard for `claude-user` alone and sends under that name only — never under ClaudeBot.** If the rules come to name Claude-User, the guard refuses and the script stops (exit 7).

**Traps:**
- **No total anywhere in the page**: the 2026-12-10 estimate (about 1 000) was 16 pages of 60 plus a last of 40.
- **Paid VIP cards (levels 1 to 5) lead the list.** On the two pages read none repeated, but if one comes back on a later page it is counted once, by id.

## Refused in writing by the publisher

> «Naudoti Portalą automatizuotais būdais (scraping, botai, spam) be raštiško Dirba.lt sutikimo»

<https://www.dirba.lt/naudojimosi-taisykles>, in the list «Vartotojui draudžiama» (what the user is forbidden); read 2026-12-10, read again 2026-12-23 (18:30:13Z), unchanged. The page dates its rules only as «effective from the day of publication».

Scope: in the list of what the user is forbidden («Vartotojui draudžiama»); no penalty is stated.

In English: using the Portal by automated means (scraping, bots, spam) without Dirba.lt's written consent.

No sum of money is named and no clause names AI. The rules file repeats none of it for Claude-User, so `allowed()` cannot see it.

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.dirba-lt.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `dirba_lt.py` sends nothing to this site, not even for the rules; the warning quotes the clause above.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10, and on 2026-12-23 in the single Q56 reading (the pilot's lift of 18:29:39Z: rules, terms, `/siulo-darba`, `/siulo-darba/p,2`; last request 18:30:56Z). The script has never been run against the site: it is off.

**Ticket:** #2294 (adapter).

**Never:** an account, a CV or a job-seeker section («Ieško darbo»), a contact, a search or filter URL, a request under ClaudeBot.
