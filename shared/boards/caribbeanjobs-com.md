# Board adapter — CaribbeanJobs.com (`www.caribbeanjobs.com`, sixteen countries of the Caribbean): shipped as `caribbeanjobs.py --country <CC>`: every list a country's landing page links, or the search its own form submits, each with its own pager, deduplicated by advert id — **JM 363, TT 174 emitted; no total stated**; ClaudeBot refused by name, Claude-User under `*`

<!-- verified: 2026-12-23 -->

<!-- hosts: www.caribbeanjobs.com -->
<!-- script: caribbeanjobs.py -->
<!-- countries: JM TT BB DM VC AG LC BS BM KY GY AI VG GD KN SR -->
<!-- terms-read: no-clause · https://www.caribbeanjobs.com/about/terms · 2026-12-23 -->
<!-- content: measured · **#2833, 2026-12-23: ten more instances, each linked by `/job-locations`, each run once, as emitted: `--country LC` (16:48:06Z) 3, by its landing page's own GET form (the search route, Q88); BS 5, BM 7, KY 3, GY 22 by their city lists (16:48:44–16:49:15Z); AI 2, VG 4, GD 10, KN 3 by their whole-country list (16:49:15–16:49:31Z); SR 1 by its form (16:49:31Z); every run exit 0, every record placed in its own country (multi-country adverts name others too).** Montserrat's landing page (16:48:31Z) linked no list and carried no form: not declared · 2026-12-23 -->
<!-- content: measured · **#2557, 2026-12-20: three more instances, each linked by `/job-locations`, and promoted cards read.** `--country BB` 10:44:05Z, exit 0: 12 lists linked by `/Barbados`, 13 pages, 0 unread; 122 card appearances, 72 repeats; **50 emitted**. `--country DM` 10:44:32Z, exit 0: the whole-country list `/East-Caribbean/Dominica-Jobs` linked by `/Dominica`, **1 emitted**, a promoted card the parser of #1982 had missed. `--country VC` 10:44:36Z, exit 0: `/East-Caribbean/St-Vincent-and-the-Grenadines-Jobs`, **9 emitted**. `/Bahamas` links no Bahamas list (its 6 cards are site-wide Jamaican recommendations), so it is not an instance **Antigua and Barbuda (#2821): `caribbeanjobs.py list --country AG`, 2026-12-23 15:57:40–15:57:43Z, exit 0 — `/job-locations` links `/Antigua-and-Barbuda`, whose landing page links 1 list; 3 adverts, 3 emitted, all in St. John's, updated 2026-11-25 to 2026-12-22.** · 2026-12-23 -->
<!-- content: measured · **`caribbeanjobs.py list --country JM`, 2026-12-09 17:23:02–17:25:11Z, exit 0: 36 lists linked by `/Jamaica`, 64 pages read, 0 unread; 1 114 card appearances, 751 of them an advert already met in another list; 363 emitted. `--country TT`, 17:25:11–17:26:34Z, exit 0: 35 lists, 41 pages, 0 unread; 496 appearances, 322 repeats; 174 emitted. 6 adverts are in both countries' lists.** The site states no total. ab's measurement of 15:52Z is kept below. · 2026-12-09 -->
<!-- witness: none — no total stated; the lists overlap across categories and regions · 2026-12-09 -->

**Not `caribbeanjobsonline`:** that card is a different host.

**The route:** `/browse-all` links the country landing pages (`/Jamaica`, `/Trinidad-and-Tobago`,
and 20 locations on `/job-locations`). Each landing page links its category and region lists
(37 for Jamaica). The 6 adverts on a landing page are site-wide features, the same everywhere.
The lists are server-rendered and write their own pager.

**Rules:** ClaudeBot is named and refused. Claude-User is not named, so `*` governs, and it allows
the lists, `?Page=N`, `?PerPage=100` and the adverts.

**Other locations, read the same minute:** `/St-Lucia` (2 sub-lists) and `/Antigua-and-Barbuda`
(1 sub-list). They count only once an adapter has exercised them.

## Shipped 2026-12-09 (#1982): `caribbeanjobs.py`

**The route.** `/<Country>` (the landing page `/browse-all` links), then every list it links:
`/<Country>/<Category-or-Region>-Jobs`, 36 for Jamaica and 35 for Trinidad and Tobago. Each list
is walked with the `?Page=N` it writes, up to the highest page named. `?PerPage=100` is not used.
The six site-wide features on the landing page are not read. **Every URL is guarded with
`agents=("claude-user",)`**, and we present as Claude-User. ClaudeBot is refused by name.

**An advert sits in several lists** (a category and a region). Records are deduplicated by
advert id within a country, and the run line counts the repeats: Jamaica 751 of 1 114 card
appearances, Trinidad and Tobago 322 of 496. **6 adverts appear in both countries' lists.**
Each run emits them under its own `country`, with the same `ledger_id`, so the ledger keeps one.

**The record** comes from the card: id, title, company (55 JM and 35 TT cards hide it), salary as
shown, «Updated DD/MM/YYYY», places, URL. **The card's short description is never emitted**
(#75). No deadline is written on the card, and the lists show live adverts only. Jamaica's oldest
«Updated» date was 2026-02-26 on the day of the run.

`/St-Lucia` and `/Antigua-and-Barbuda` exist too (ab, 15:52Z). **They are not declared** until
the adapter has exercised them.

## Three more instances, and the promoted cards (2026-12-20, #2557)

`/job-locations` (200, 10:42:01Z) links the country landing pages of the Caribbean. Four of them were read, each once,
with no address composed:

| Landing page | What it links | Instance |
|---|---|---|
| `/Barbados` | 12 lists `/Barbados/<Category-or-Region>-Jobs`, the Jamaican shape | **`BB`**: every list, as for JM and TT |
| `/Dominica` | one whole-country list, `/East-Caribbean/Dominica-Jobs` (plus its `?PerPage=` variants, not used) | **`DM`**: that list only, with its own pager |
| `/St-Vincent-and-the-Grenadines` | `/East-Caribbean/St-Vincent-and-the-Grenadines-Jobs` | **`VC`**: that list only |
| `/Bahamas` | no Bahamas list; its 6 cards are the site's Jamaican «recommended» adverts | **none**: no path is guessed |

The whole-country link is written in **double quotes** on those landing pages. For `DM` and `VC`, the category lists of
other countries that a landing page also links are never read.

**Promoted cards.** Dominica's only advert is a promoted card: `class="module job-result job-card highlighted"`, and its
link is `/<slug>-Job-<id>.aspx?p=1|application_confirmed' alt=promoted`. The patterns of #1982 required a bare
`job-card` and a link ending at `.aspx'`, **so they skipped every promoted card, on Jamaica and Trinidad as well**. Both
forms are read now, and the URL is cut before `?`. The JM and TT runs of 2026-12-09 were not repeated, so their figures
above may be short by their promoted cards.

The live runs are on the first `content:` line of this card.

## Antigua and Barbuda (#2821, 2026-12-23)

Found by the coverage pass on Antigua and Barbuda: a web search returned `/Antigua-and-Barbuda/St-John-Jobs`. The terms
(`/about/terms`) were read again on their own first, unchanged: `no-clause`. `/job-locations` links `/Antigua-and-Barbuda`;
its landing page links **one** list, `/Antigua-and-Barbuda/St-John-Jobs`, read like Jamaica's (not a whole-country list).

Live, 15:57:40Z, exit 0: **3 adverts, 3 emitted** — an accountant (employer hidden on the card), a conference and events
manager (American University of Antigua College of Medicine), a head butler (Royalton Hotels & Resorts); all in St. John's,
updated 2026-11-25 to 2026-12-22. **One title arrived with a zero-width character between every letter** («Accountant» as
served); the adapter emits it as served, and that is a pre-existing behaviour of the record, not of this instance.

## Ten more countries, and a search route (#2833, 2026-12-23)

The pilote's coverage pass on Saint Lucia found that `/St-Lucia` links no list.

- **Its only result link** is `/ShowResults.aspx?Keywords=&Location=85`, the footer's St Kitts and Nevis entry, not Saint
  Lucia: its 3 results were placed in Grenada, St Vincent and St Kitts.
- **What the page does carry** is the site's own GET search form, «Find Jobs In St Lucia», whose place select opens on
  the whole country (`129`). Submitting it as served, with no keyword, is a read (Q88).
- **`searched()` takes that first option from the form on the landing page itself**, and reads nothing if the form names
  another country. The search list writes its pager as `&amp;Page=N`.

The other ten places `/job-locations` links were then each probed once (one landing page each, 16:48:17–16:48:35Z) and
sorted by what their landing page carries:

- **City lists, like Jamaica:** Bahamas (2 lists), Bermuda (3), Cayman Islands (1), Guyana (6).
- **A whole-country list, like Dominica:** Anguilla, British Virgin Islands, Grenada, St Kitts and Nevis.
- **The search form, like Saint Lucia:** Suriname.
- **Nothing:** Montserrat linked no list and carried no form. It is not declared.

Every one of the nine read at least one job, so all nine are declared. «Other Caribbean» is not a country and is not read.

