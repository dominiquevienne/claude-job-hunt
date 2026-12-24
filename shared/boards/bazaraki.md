# Board adapter — Bazaraki (`www.bazaraki.com`, Cyprus): the «Jobs» section of Cyprus's general classifieds site — **`bazaraki.py list --from`: the list pages the user's own browser saved, 60 jobs a page; 842 stated on 2026-12-24** (#2845)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.bazaraki.com -->
<!-- script: bazaraki.py -->
<!-- countries: CY -->
<!-- terms-read: permitted-in-writing · https://www.bazaraki.com/about/rules/ · 2026-12-23 -->
<!-- content: measured · **the list page saved by the owner from their own browser, 2026-12-24 (917 484 B): `bazaraki.py list --from` read 60 of its 60 cards, 60 distinct, the contract filled on 60/60, 14 promoted (VIP/TOP); the page states 842; its pager links pages 2, 3 and 15** · 2026-12-24 -->
<!-- witness: the count in the list's own `h1` («Jobs in Cyprus 842»), against the cards read · 2026-12-24 -->
<!-- route: browser · 60 · 2026-12-24 -->

**What it is:** Cyprus's general classifieds site (BZRK LTD, Nicosia). Its «Jobs and services» section holds job adverts from employers, agencies and individuals, in Greek, English and Russian.

## The route

Our client is answered with a challenge: `/jobs-and-services/` gave **HTTP 403, 5 678 B, «Just a moment...»** on 2026-12-23 at 17:31:58Z (`bin/fetch-body.py`, Claude-User). It was not retried and is never defeated. Under Q40 and Q94, a challenge served to our client does not close the tab. A tab of the user's own browser showed the list with no challenge: the pilot's tab and the page the owner saved from it, both on 2026-12-24.

- **`bazaraki.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.bazaraki.com/jobs-and-services/` in the user's own browser. If a check is shown, the user passes it; nothing is clicked for them.
  2. Save the page as «Web page, HTML only».
  3. Run **`bazaraki.py list --from <file> [<file> …] [--read-at YYYY-MM-DDTHH:MMZ]`**.
  4. For more, open the `?page=N` addresses the page's own pager links. No address is composed.
- The run says how many were read, against the count the page states.

## The page and the record

- **The list:** an `h1` states the count. 60 cards are `div[data-component=JobCardDesktop]`, with schema.org JobPosting microdata (`title`, `salaryCurrency`, `baseSalary`). Each card's link carries `data-marker="listing-advert_card-advert:<id>"` to `/adv/<id>_<slug>/`. A link whose id disagrees, or which is not on the host over https, does not count, and the run exits 6.
- **Promoted cards** (VIP, TOP) repeat across the list. They are deduped by id, within a page and across pages.
- **The record:**
  - id, address, title;
  - the salary as printed («€1.400», «€ 1.500 - 2.500», «Salary is negotiable»), with its amount and currency when the microdata gives them;
  - promoted or not, job type, experience and work mode from the features line;
  - the place («Nicosia — Latsia - Agios Eleftherios») and its city.
- **The date** is relative: «Today», «Yesterday», «N hours ago», «N days ago», «N weeks ago», «N years ago».
  - `posted_at` is counted back from `--read-at` (default: now), with a `posted_precision` of hour, day, week, month or year. It never claims a day the card does not give.
  - Any other phrase leaves both null and keeps `posted_ago`.
- **Never emitted:**
  - the poster's name: an `<img alt>` and a bold span beside a «verified» badge, a person or a company, and the card does not say which;
  - the description, which carries phone numbers and e-mail addresses;
  - the favourite button.

## Two texts of this publisher disagree

The «Terms and conditions» (`/about/rules/`, read 2026-12-23 at 17:30:36Z) forbid it:

> «use any robot spider, scraper or other automated means to access Bazaraki and collect content for any purpose» (§ 5.3.1 (f))

- **§ 4.1** forbids «any automated systems or other software, including bots or spiders […] for the purpose of scraping data».
- **§ 4** forbids using the content to train «or operating artificial intelligence or machine learning models» without written consent, and reserves text and data mining.
- **§ 4.4** names suspension, legal action, damages and injunctive relief. No sum of money is named.
- **§ 5.3.1 (l)** forbids bypassing «measures used to prevent or restrict access». The adapter bypasses nothing. It sends no request and never clicks a check. **A human passing their own browser's check is ordinary use, not a bypass by us** (the pilot, 2026-12-24, under Q40 and Q75).

Allowed in writing: «User-agent: anthropic-ai / User-agent: ClaudeBot […] Allow: /»

That is `robots.txt` (read 2026-12-23 at 17:30:19Z, 1 332 B). Its group names GPTBot, OAI-SearchBot, anthropic-ai, ClaudeBot, PerplexityBot, Google-Extended, cohere-ai, Applebot-Extended and Diffbot. CCBot and Bytespider get `Disallow: /`.

**The reading:** the more permissive text applies, because the rules name our tokens and allow them (owner, Q52, `shared/reading-terms.md`; the pilot's ruling of 2026-12-23 on #2845, in the Magneto365 shape). The board is not off by default. If that group goes, the terms apply again and the board is to be turned off. Nothing it emits is used to train a model.

## Tests

`tests/fixtures/bazaraki-list.html` is **cut** from the owner's saved page (md5 `25b1b0c9…`): the `h1`, ten cards chosen for their shapes, and the pager. It is **scrubbed**: every `<img>`, the bold poster span, every description, and the favourite button. No script, token or Cloudflare parameter is in it. `test_the_fixture_carries_nothing_personal` holds this.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-23: the rules, the terms and the list (the 403 above, 17:31:58Z, the last). Since then, nothing has been requested by us; the list was read from the owner's saved page.

**Ticket:** #2845 (adapter).

**Never:** an account, a poster's page or profile, a phone number, an e-mail address, a message to a poster, `/adv/<id>/` pages (the list is enough), a filtered list (`attrs_`, `?saved_search`).
