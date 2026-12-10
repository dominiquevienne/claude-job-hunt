# Board adapter — No Fluff Jobs (`nofluffjobs.com`, Poland): shipped as `nofluffjobs.py` — **a declared SAMPLE: 596 adverts, the site's selection, of 20516; the rest under `Disallow: /api/`**

<!-- verified: 2026-12-10 -->

<!-- hosts: nofluffjobs.com -->
<!-- script: nofluffjobs.py -->
<!-- countries: PL -->
<!-- content: measured · **`nofluffjobs.py list`, 2026-12-10 07:49:15–07:50:30Z, exit 0: sample 596, the site's selection, of 20516; the rest under `Disallow: /api/`. 38 pages read once each (`/pl` and the 37 categories it links), 0 unread, 101 repeats, 0 older than 60 days** · 2026-12-10 -->
<!-- witness: `/pl`'s own state: `totalCount` 20516 (an advert counted once per place), `divs` 3187 (each advert once) · 2026-12-10 -->

**This is not coverage.** The adapter emits the first page of `/pl` and of each category, as the site
chose and ordered it. An advert that is absent from the run may well be on the site.

**What it is:** the Polish IT board known for showing salary ranges (Grupa Pracuj), now with sales,
finance, logistics and other categories beside IT.

**The rules:** `*` is `Allow: /` with `Disallow: /api/`, `/posting/`, `/pl/posting/` (and the other
languages), `/pdf/`, `/not-found*`, `*/job/job/*` and `/signal`. Claude-User falls under `*`. **The
site pages its list through `/api/search/posting`, which `Disallow: /api/` refuses on every route, a
browser tab included.** So nothing beyond the first page of each list is read. `gate()` asks the rules,
then refuses any URL but `/pl` and `/pl/<category>`: no `/api/`, no `/pl/posting/`, no advert page, no
query.

**The route:** the pages are server-rendered Angular, and each embeds its list in
`<script id="serverApp-state" type="application/json">`: up to 20 `postings`. `/pl` adds 8 «offers of
the day». The HTML links the same adverts; if the links and the state disagree, or a category page holds
no list, the page is named and the run exits 6. `/pl/companies` and `/pl/kalkulator-wynagrodzen`
(a salary calculator) are linked too and are not lists.

**What the stated total counts:** `totalCount` counts an advert once per place it names. The «Remote»
label and each of the 16 provinces are places too. **On the 7 category pages that fit on one page
(2026-12-10), it equalled the sum of the places, and `divs` the number of adverts, on all 7.** So 596
compares with the 3187 adverts `/pl` counted, not with 20516. The pages come from a cache: `/pl` read
at 07:44:06Z was 13 hours old and said 21006.

**The record** comes from the state: title, employer, place, `work_mode` (`hybrid`, `remote`, `onsite`,
`fieldwork`), category, seniority, salary, contract, `posted` (first posting) and `renewed`. On the 596:

- **259 carry no salary** (43 %). The card then shows «Sprawdź zarobki» or no amount, and
  `salary_*` are None; the currency and period in the state are not emitted without an amount. A
  `salary_min` of 0 is the site's «bezpłatny staż» (unpaid internship, 4 adverts). Another 4 give a lower
  bound only.
- **`renewed` is empty on 88**: an advert not yet renewed. No deadline is given. An advert first posted
  more than 60 days ago is set aside (`--max-age`); the oldest here was posted on 2026-10-27.
- **Country** is the one its places name: 591 in Poland, and one each in Sweden, Hungary, Serbia and
  Ukraine. One names both Poland and Ukraine: its country is None.
- **Place** is the cities as the site writes them, so «Warszawa; Warsaw» occurs. A fully remote advert
  with no city says «Remote».

**Checked against the cards the pages show:** title, employer and lower salary bound agree on the 596
(the 4 unpaid internships show words, not 0).

**Not carried:** the description (on the advert page, never opened), the skills, the street address and
the coordinates. The state holds no contact. What can still slip through is a person's name written in a
title or used as an employer's name.
