# Board adapter — Astana Hub (`astanahub.com`, Kazakhstan): the vacancy board of the State-backed technology park — **`astanahub.py list --from`: the page the user's own browser saved, 10 vacancies before scrolling; 312 stated on 2026-12-24** (#2722)

<!-- verified: 2026-12-24 -->

<!-- hosts: astanahub.com -->
<!-- script: astanahub.py -->
<!-- countries: KZ -->
<!-- terms-read: no-clause · https://astanahub.com/en/term_of_use/ · 2026-12-24 -->
<!-- content: measured · **the vacancy page saved by the owner from their own browser, 2026-12-24 (299 248 B): `astanahub.py list --from` read 10 of its 10 cards, the contract filled on 10/10 (salary on 4); the page states 312; page 1 read, no walk yet — the rest loads as the page is scrolled** · 2026-12-24 -->
<!-- witness: the count above the list («312 Vacancies»), against the cards read · 2026-12-24 -->
<!-- route: browser · 10 · 2026-12-24 -->

**What it is:** the vacancy board of Astana Hub, the Corporate Fund «International Park of IT Startups "Astana Hub"». It lists IT, product, marketing and sales posts, mostly in Astana and Almaty, many of them internships.

## The route

Our client is answered with Cloudflare's block page: the root `/en/` gave **HTTP 403, «Sorry, you have been blocked»** on 2026-12-22 at 11:10:26Z (`bin/fetch-body.py`, Claude-User). It is never defeated. A tab of the user's own browser shows the list with no challenge: the pilot's tab and the page the owner saved, 2026-12-24 (Q40, Q94).

**The rules** (`robots.txt`, 200, 421 B, 2026-12-22 11:10:21Z): `*` refuses `/admin/`, `/api/`, `/search/`, `/media/`, `/static/` and others. `allowed()` permits `/en/vacancy/` and `?page=2` (`certain: True`). **No `Crawl-delay`**, and the adapter sends no request: the only pace is the user's own scrolling.

- **`astanahub.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://astanahub.com/en/vacancy/`. If a check is shown, the user passes it; nothing is clicked for them.
  2. The list loads more cards as it is scrolled (`#next-page-url`). Scroll as far as wanted.
  3. Save the page as «Web page, HTML only».
  4. Run **`astanahub.py list --from <file>`**.
- When the saved page still had more to load, the run says so: what was not scrolled to is NOT READ, neither absent nor zero.

## The page and the record

- **The cards** are `div.vacancy-item`, with no `<a>`. The address sits in the card's `onclick` (`window.location.href='https://astanahub.com/en/vacancy/<id>'`), and the id again in `vacancyCardStatus(<id>, …)`. The two must agree, and the address must be exactly that form, or the card does not count (exit 6).
- **The record:**
  - id, address, title, employer;
  - the day published («Published Dec. 24, 2026», Django's month abbreviations);
  - the salary as printed («from 150 000 ₸ to 400 000 ₸»), with its bounds in KZT, or null (6 of 10 on 2026-12-24);
  - the city (the pill with the location icon), the schedule and type pills, and `work_mode: remote` when «Remote work» is one of them.
- **Never emitted:** the excerpt (the publisher's own HTML), logos, the like and share controls, and the card's viewed or applied state, which belongs to whoever is signed in.

## Terms of use

**«User Agreement»** (`https://astanahub.com/en/term_of_use/`, linked by the root's footer). The pilot read it in a tab on 2026-12-24, about 12:1xZ, with no challenge. The footer also links «Privacy Policy» and «Cookies Policy».

- **§ 1.1:** use means consent, and the terms may change without notice.
- **§ 2.4.2:** grounds for blocking an account. **§ 4:** Kazakh law, the Astana economic court.
- **No clause names robots, automated access, scraping, data mining or AI** (`no-clause`).
- **§ 2.1.2:** the user is «Not to perform actions aimed at harming the interests of the Fund, impeding the functioning of the IP, the use of IP materials without the consent of the IP Administration and the Fund».

**The reading** (the pilot, 2026-12-24): one job seeker reading public vacancies in their own browser, at human pace, with each application sent to the source, neither impedes the system nor reuses its materials. That is the purpose of the vacancy section («apply for suitable vacancies»). **On by default.** If the Fund objects in writing, the board goes off.

## Tests

`tests/fixtures/astanahub-list.html` is **cut** from the owner's page (md5 `9a063d2a…`): the count line, seven cards chosen for their shapes, and the next-page marker. It is **scrubbed**: every `<img>` except the location icon (normalized to `location.svg`), every excerpt, and the like and share block. No script, style, header, login form, csrf token or filter is in it. The owner was not signed in: every card's state is `new`, and nothing is liked. `test_the_fixture_carries_nothing_personal` holds this.

**Ticket:** #2722 (adapter).

**Never:** an account, a sign-in, the like, share or apply controls, `/api/`, `/search/`, a vacancy page (the list is enough).
