# Board adapter — Lako do posla (`www.lakodoposla.com`, Serbia): a national portal — **`lakodoposla.py list --from`: page 1 of the newest adverts, saved in the user's own browser, 21 a page; 131 stated on 2026-12-24; the pager is refused by the site's rules** (#2189)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.lakodoposla.com -->
<!-- script: lakodoposla.py -->
<!-- countries: RS -->
<!-- terms-read: no-clause · https://www.lakodoposla.com/uslovi · 2026-12-24 -->
<!-- content: measured · **the `/oglasi` page saved by the owner from their own browser, 2026-12-24 (170 370 B): `lakodoposla.py list --from` read 21 of its 21 cards, the contract filled on 21/21 (both dates on 21); the page states 131; page 1 read, no walk — `?page=N` is refused by the rules (`Disallow: /*?`)** · 2026-12-24 -->
<!-- witness: the count above the list («131 rezultata vaše pretrage»), against the cards read · 2026-12-24 -->
<!-- route: browser · 21 · 2026-12-24 -->

**What it is:** A Serbian portal named by the press (N1), in no card and no issue before 2026-12-10.

## The route

**Over plain HTTP the pages are shells.** `/oglasi/` gave 200 and 24 178 B on 2026-12-10 at 08:20:35Z, with 0 adverts. `/poslovi/beograd` had 0 too. An advert page is titled «LDP - undefined - undefined». The site is a Next.js export, and its list is filled by script. A tab of the user's own browser shows it with no sign-in and no challenge: a real tab on 2026-12-10, then the pilot's tab and the page the owner saved, 2026-12-24.

- **`lakodoposla.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.lakodoposla.com/oglasi`.
  2. Save the page as «Web page, HTML only».
  3. Run **`lakodoposla.py list --from <file>`**.
- **Page 1 only.** The rules (`robots.txt`, 200, 359 B, 2026-12-24 12:27:41Z) refuse `/*?`, every address with a query, so the pager `/oglasi?page=N` is refused (bound 1).
  - The run says «21 of 131 read», and that pages 2+ are refused by the site's rules: NOT READ, neither absent nor zero. Only `override_robots`, set by the user, opens them.
  - The rules also refuse `/index.php*`, `/lozinka/`, `/email/`, `/profil/`, `/registracija/`, `/prijava/`, `/error` and `/404`. **No `Crawl-delay`**, and the adapter sends no request.
- **Narrower pages with no query, linked by the list page itself**, are allowed: 56 categories (`/oglasi/kategorije/<x>`), 5 kinds (`/oglasi/vrste/<x>`), `/oglasi/model/rada/posao-od-kuce`, and places (`/poslovi/<city>`). Each is a page 1 the user may save and give to `--from`. None was probed.
- *On 2026-12-10 the tab followed `?page=2` (21 adverts, none in common with page 1). That was before the rule was weighed: that address is refused, and it is not read again.*

## The page and the record

- **The class names are generated** (styled-components) and change with each build. The parser keys on the addresses and the two icons, never on a class.
- **Each card:** the employer link `/poslodavci/<id>`, the title link `https://www.lakodoposla.com/oglasi/<slug>-<id>` with its `<h3>`, the place beside the location icon («Beograd», «Beograd +2»), and the two dates beside the clock icon («24.12.2026 - 23.01.2027»).
- **The record:**
  - id, address, title, employer, city;
  - `more_places` (the «+N»);
  - `posted_at`, and `closes_at` (kept only when it is not before the publication day).
- **Never emitted:** logos, and the save (star) control.

## Terms of use

**«Uslovi i prava korišćenja»** (`https://www.lakodoposla.com/uslovi`, linked by the list page). The address serves a Next.js shell with no text (200, 23 043 B, 12:27:50Z). **The text was read from the page's own chunk:** `https://www.lakodoposla.com/_next/static/chunks/pages/uslovi-6550f16456c2b2da.js` (200, 9 415 B, 2026-12-24 12:28:08Z), 3 518 characters.

- **No clause names robots, automated access, scraping, data mining or AI** (`no-clause`).
- «Svi posetioci imaju pravo da besplatno koriste sadržaje www.lakodoposla.com portala, ukoliko ne krše pravila korišćenja.»
- «Neovlašćeno korišćenje bilo kog dela portala smatra se kršenjem autorskih prava www.lakodoposla.com portala i podložno je tužbi.» The portal claims copyright over its own texts, visuals, databases and code.
- The rest covers liability, outside links, privacy, and changes without notice.

**The reading** (code-europe, agreed by the pilot on 2026-12-24): one job seeker reads the public list in their own browser, and the adapter emits titles, employers, places and dates, with no texts and no logos. Each application goes to the source. Nothing is republished, and the content is not reused. **On by default.** If the publisher objects in writing, the board goes off.

## Tests

`tests/fixtures/lakodoposla-list.html` is **cut** from the owner's page (md5 `7ada147d…`): the count block, six cards (each from its employer link to its «SAZNAJTE VIŠE» link), and the pager. It is **scrubbed**: every `<img>` except the location and clock icons (normalized), logos, and the save button. No script, nav, search form or footer is in it. `test_the_fixture_carries_nothing_personal` holds this.

**Read** by `bin/fetch-body.py` as Claude-User:
- on 2026-12-10, the guard on each path first;
- on 2026-12-24, the rules, `/uslovi` and its chunk, under the pilot's yes. The last request was at 12:28:08Z.

**Ticket:** #2189 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact, an address with a query (`?page=N` included, unless the user sets `override_robots`), `/prijava/`, `/profil/`.
