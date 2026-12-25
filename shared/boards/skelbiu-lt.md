# Board adapter — Skelbiu.lt, siūlo darbą (`m.skelbiu.lt`, Lithuania): the jobs of a classifieds site — **`skelbiu_lt.py`, OFF BY DEFAULT: the job offers «Siūlo darbą» against their stated count (6 884), 24 a page**

<!-- verified: 2026-12-23 -->

<!-- hosts: m.skelbiu.lt -->
<!-- script: skelbiu_lt.py -->
<!-- countries: LT -->
<!-- terms-read: forbids-automation · https://m.skelbiu.lt/taisykles/bendrosios-salygos · 2026-12-23 -->
<!-- terms: forbids-automation · § 8.2.3 · 2026-12-23 -->
<!-- content: measured · **Q56 reading, 2026-12-23: `/skelbimai/paslaugos-darbas/siulo-darba/` (200, 19:53:33Z) states «6 884 skelbimai» and holds 24 cards, 2 of them paid bold ones, with `rel="next"` to `…/siulo-darba/2`; page 2 was not read** · 2026-12-23 -->
<!-- witness: the list's own «6 884 skelbimai» · 2026-12-23 -->

**What it is:** Lithuania's large classifieds site. Its «Darbas, paslaugos» section (9 174 on 2026-12-23) mixes services with work; **«Siūlo darbą» (job offers) is the subcategory the section links itself**, and the one read here. On 2026-12-10 only one trade under it had been read (farming, 63).

**`skelbiu_lt.py list [--pages N] [--limit N]`** reads `/skelbimai/paslaugos-darbas/siulo-darba/`, then `…/siulo-darba/2`, `/3`… — the address the page's own `rel="next"` gives. It stops at the first of: no `rel="next"`, the stated count reached, a page with no card it had not read, or `--pages` (20 by default, 480 adverts; 6 884 at 24 a page is 287 pages). Every run prints which one stopped it, and how many it read against the count stated.

**The record** (from the card; no advert page is opened):
- id, address `https://m.skelbiu.lt/skelbimai/<slug>-<id>.html`, title;
- the poster's name when the card prints one (a firm or a person: 18 of the 24 cards read), place, the salary as printed;
- the day or age as printed («prieš 2 d.», «gruodžio 18 d.»): **the card gives no year**, and none is invented;
- whether the card is a paid bold one, and country LT.

A card that lacks its title, place or day, or whose two ids disagree, is counted and makes the run partial (exit 6).

**The rules** (`robots.txt`, read 2026-12-23 19:52:45Z): the `*` group has `Allow: /` and refuses only `/ajax/`, `/select/`, `/selector/` and the `detailsSearch`, `keywords`, `orderBy` and `mod=ajax` parameters. **Neither `Claude-User` nor `ClaudeBot` is named**; `anthropic-ai` and `Claude-Web` are refused by name, among other AI crawlers. The script asks the guard for `claude-user` and sends under that name.

**Traps:**
- **Only page 1 was read.** The reading's fifth request went to the list itself, after the root and the section. The pager's shape comes from the page's own `rel="next"` and pager links, and the script follows `rel="next"` only. If page 2 turns out to hold no card, the run says so («page 2 held no card at all») rather than counting a zero.
- **The card's line is «[poster, ]place, day», read by position.** On one card read it was «Marijampole, Kita, prieš 2 d.»: a town where the poster's name goes, and «Kita» (other) as the place. The script cannot tell them apart, and the record keeps what the position gives.
- **The place is where the advert is posted from; the work may be abroad.** Titles say «Danijoje», «Vokietijoje», and a «Darbas užsienyje» subcategory (211) sits under the same list. `country` is LT for all.
- **Paid bold cards** may come back on later pages: counted once, by id.

## Refused in writing by the publisher

> «nenaudoti automatizuotų priemonių, įskaitant interneto robotais (angl. bots), duomenų nuskaitymo (angl. scraping), indeksavimo ar bet kokio kito tipo kompiuterinėmis programomis, skirtomis kopijuoti, apdoroti, analizuoti, saugoti ar perkelti Svetainių turinį»

<https://m.skelbiu.lt/taisykles/bendrosios-salygos>, read 2026-12-10, read again 2026-12-23 (19:52:48Z), § 8.2.3, among what the user undertakes (§ 8.2 «Jūs įsipareigojate»).

Scope: among the user's undertakings (§ 8.2); § 8.2.2 also forbids reproducing, copying or using the content for text and data mining or for building, training, improving, testing or analysing artificial intelligence systems; no penalty is stated.

In English: the user undertakes not to use automated means, including internet robots (bots), data scraping, indexing or any other kind of computer program meant to copy, process, analyse, store or move the Sites' content.

**§ 8.2.2, which names AI**, word for word: «neatgaminti, nekopijuoti ir nenaudoti Svetainių turinio tekstų ir duomenų gavybos, dirbtinio intelekto sistemų kūrimo, apmokymo, tobulinimo, testavimo, analizės bei panašiais tikslais». It was not on the card before the re-read of 2026-12-23. **Same regime** (owner, Q48/Q51): off by default, and the warning says it. No sum of money is named. The rules file repeats none of it for our names, so `allowed()` cannot see it.

**Off by default** (owner, 2026-12-10, Q46; Q48). Until the user writes `boards.skelbiu-lt.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `skelbiu_lt.py` sends nothing to this site, not even for the rules; the warning quotes § 8.2.3 and names § 8.2.2.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-10, and on 2026-12-23 in the single Q56 reading. The pilot's lift was at 19:52:30Z, for 5 requests: rules, terms, the root (only to follow its own job link), the section «Darbas, paslaugos» (19:53:15Z), and «Siūlo darbą» (19:53:33Z, the last). No path was composed. The script has never been run against the site: it is off.

**Ticket:** #2295 (adapter).

**Never:** an account, a CV or the job-seekers' subcategory («Ieško darbo»), a contact, a search, filter or ordering URL, the services subcategories.
