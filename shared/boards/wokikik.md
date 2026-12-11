# Board adapter — Wok i Kik (`wokikik.com`, Vanuatu): «All the jobs in Vanuatu», an aggregator that names each ad's source — `wokikik.py list`, **91 ads on 4 pages through the site's own «Next jobs» link, each with its closing date and its board (Daily Post 24, Vanuatu Wok 16, LinkPS 9, posted on the site 41)**

<!-- verified: 2026-12-09 -->

<!-- hosts: wokikik.com, www.wokikik.com -->
<!-- script: wokikik.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://wokikik.com/ · 2026-12-10 -->
<!-- content: measured · **`wokikik.py list` read `/`, `/?page=2`, `/?page=3`, `/?page=4` on 2026-12-09 04:24:47–04:24:54 UTC: 91 cards, 91 distinct ads, then no «Next jobs» link** — title, organisation, url, `closes` and `via` on 91 of 91; closing 2026-12-09 → 2027-01-08; by source DP 24, VW 16, LinkPS 9, advert 1, wokikik 41; contacts withheld on 0 · 2026-12-09 -->
<!-- witness: the walk to the page with no «Next jobs» link (page 4) — the site states no total; filter counts overlap and are not one · 2026-12-09 -->

**Vanuatu's third adapter, after `pacificislandjobs` and `psc_vu.py`; both public employment
services are unreadable tonight (`employmentvanuatu.md` timed out, #1585; `lebakonect.md`
answers HTTP 500 on every page, #1586). Measured 2026-12-09 04:22:20–04:24:54 UTC; issue
#1864.** The address comes from a consulting firm's Devex profile calling it Vanuatu's only
online jobs website; nothing was composed.

```
rules        /robots.txt   `*`: Allow: / and Content-Signal: search=yes,ai-train=no,use=reference;
                           ~30 named tokens refused /, ClaudeBot, anthropic-ai and Claude-Web
                           among them — Claude-User NOT named, so `*` binds it: open (certain);
                           no Crawl-delay — the pace is ours, 2 s; no Sitemap
the list     /             `<article class="job-card" data-publication-id="job_<hex>">`, about 30
                           a page, soonest closing first; «Next jobs» → /?page=N while more remain
not the list /jobs-index/  statistics; feed-scroll.js posts usage events only — never sent
```

**Who may read it.** The file refuses ClaudeBot by name and does not name Claude-User; since
2026-09-07 a named refusal of ClaudeBot does not bind Claude-User, and `*` allows `/`.
**`ai-train=no` refuses a use this project does not make** (`shared/robots-policy.md`): the rows
from this host are reference for a person's job search, and never training data.

**An aggregator, and it says so card by card.** Each card's source tag is kept as `via` — «DP»
(`dailypostjobs.vu`, the Daily Post's board), «VW» (`vanuatuwok.vu`), «LinkPS»
(`linkps.com`, a recruitment agency), «advert» — and an ad posted on Wok i Kik itself (`via:
wokikik`) links to the site's own `/jobs/job_<hex>`. **`url` is where the card sends the
reader**: the source board's page when there is one. The two national boards it reveals have
no card yet.

**Closing date.** `closes` is the card's `datetime` read in Pacific/Efate: `…T12:59:59.999Z`
is 23:59:59 in Port Vila, the closing day's last second.

**Fields.** `id` and `ledger_id` (`wokikik:job_<hex>`), `url`, `title`, `employer` (the card's
organisation), `closes`, `via`. Title and employer are scrubbed of telephones (Vanuatu's
7-digit plan included, #1829) and e-mails. Logos never leave.

**Exit codes.** 2: the first page in error or without a card (read twice, ten seconds apart).
6: a later page in error, a page that brings nothing new, or an unreadable card; the rows read
are printed. 7/8: the rules refuse or cannot be read.
