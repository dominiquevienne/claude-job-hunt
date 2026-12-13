# Board measurement — Njuškalo (`www.njuskalo.hr`, Croatia): the national classifieds site — **the declared client is sent to an anti-bot validator (ShieldSquare, `validate.perfdrive.com`); a real browser tab is served the employment category `/posao` directly: «145 oglasa», five pages**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.njuskalo.hr, njuskalo.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- terms-read: personal-use · https://www.njuskalo.hr/info/disclaimer · 2026-12-13 -->
<!-- content: measured · **«145 oglasa» stated by `https://www.njuskalo.hr/posao` in a real browser tab, 12:24:20–12:24:40 UTC — the document answered 200 itself (`navigate`, 0 redirect), no interstitial and no widget (a passive ShieldSquare script is loaded on the page); 41 adverts `/<field>/<slug>-oglas-<id>` on page 1, pager «Stranica 1–5» (`data-href="/posao?page=N"`). The declared client is redirected to `validate.perfdrive.com` twice at 12:24:47–49Z (17 346 B, no advert)** · 2026-12-08 -->
<!-- content: indeterminate · **`/` 200 ×2 (127 293 / 126 853 B, md5 c2139f15e113 / 7e94ccee2e03), nginx, «Njuskalo.hr oglasnik», classified adverts `/<category>/<slug>-oglas-<id>`; no employment link found on the front. `/robots.txt` answers a redirect to `validate.perfdrive.com` (a ShieldSquare validation page, 200): `_robots.allowed` → open, `certain: False` — the rules were read from the validator, not from the host** · 2026-12-07 -->
<!-- witness: the list's own «145 oglasa» · 2026-12-08 -->
<!-- route: browser · 145 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the employment category directly

**Read for #1447, 2026-12-08 12:22–12:25 UTC.**

```
rules, our tool        /posao   open, certain — the `claude-user` group names
                                this project; /posao is not among its Disallow lines
our declared client    /posao   redirected to validate.perfdrive.com ×2 (12:24:47–49Z)
                                17 346 B, no advert — a ShieldSquare validation page
a real browser         /        200, the passive ShieldSquare script loads, nothing shown
                       /posao   200 on the document itself (navigate, 0 redirect)
                                no interstitial, no widget
                                «145 oglasa» — 41 adverts on page 1, pager 1–5
                                adverts  /<field>/<slug>-oglas-<id>
                                pager    data-href="/posao?page=N"
```

- **Bound 1**: the rules open `/posao` to Claude-User, read by our own tool
  (they were unread on 2026-12-07, when the validator answered `robots.txt`).
  The `claude-user` group refuses `/search`, `/*ctl=contact`,
  `/*ctl=seller_contact`, `/slicni-oglasi/` and the login paths. None is ever
  requested.
- **Where the rules are read — the browser, never the HTTP client.** The
  HTTP client is handed the validator when it asks for `robots.txt`: at
  12:27:15Z, then twice in a row at 12:34:34Z and 12:34:39Z (cd, with the code
  of #1755). The direct read at 12:24:17Z was the exception. **The rules that
  count on this host are the ones the browser was served** (6 994 B, 12:28Z,
  the `claude-user` group). Never rely on «absence of rules, `certain: False`»
  here: that is the validator talking, not the host.
- **The paged address, checked on its own** (the pilot's request, 12:27 UTC):
  `allowed('www.njuskalo.hr', '/posao?page=2')` → open but **`certain: False`**,
  because at 12:27:15Z the rules request was itself redirected to the validator
  (at 12:24:17Z it had read them directly: `/posao` open, certain). So the
  35 Allow/Disallow lines of the single group naming `claude-user` were
  evaluated against the exact addresses, from the `robots.txt` the tab was
  served (6 994 B, 12:28Z), with `*` and `$` wildcards. **`/posao`,
  `/posao?page=2` and `/posao?page=5` are matched by no line.** The same
  matcher catches its two controls: `/search?x=1` by `Disallow: /search`, and
  `/posao?ctl=contact` by `Disallow: /*ctl=contact`. Paging is therefore part of
  the route. If a later reading refuses `?page=`, the route falls back to page 1,
  declared as a sample.
- **Bound 2**: the validator stands in front of the CLIENT. The tab was served
  at once. Nothing was solved, clicked or bypassed. **A tab that ever shows the
  validator, a challenge or a checkbox is recorded as such, and the sweep stops
  there.**

### The recipe a sweep follows

1. Open `https://www.njuskalo.hr/posao` in the user's browser (take the guard on
   that exact path first). **If the page shows a validation page, «Just a
   moment...» or a checkbox, stop: `checked_run.py browser njuskalo --antibot`.**
2. Read «<n> oglasa». `<n>` is the witness.
3. Each advert is a link `/<field>/<slug>-oglas-<id>`. Read the title, the place
   and the date from the card. Follow the pager's `data-href` (`/posao?page=N`)
   while it names another page (five pages on 2026-12-08).
4. Pass the distinct adverts read as `--listed` and `<n>` as `--witness`.

**Not established**: whether the 41 links of page 1 include promoted adverts
repeated on later pages. An advert page is never opened (the contact paths are
refused, and it carries the seller's contact).
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.njuskalo.hr', '/')   open, certain False (rules read from the validator)
GET https://www.njuskalo.hr/              200 ×2
GET https://www.njuskalo.hr/robots.txt    → validate.perfdrive.com (anti-bot)
```

An anti-bot answer on the rules file is consigned, never defeated (borne 2);
the employment category is the next measure.

## What the terms of use say

Read on 2026-12-13, in a tab (our client gets a ShieldSquare challenge), in Croatian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Uvjeti i pravila korištenja» (terms and rules of use): «Nije dopušteno kopiranje i uporaba bilo kojeg dijela stranice Njuškala, uključivši podatke koje daju korisnici, bez prethodnog pismenog dopuštenja Njuškala» (copying and using any part of the site without prior written permission is not allowed). The only robots named are those that send messages automatically («rabiti robote ili skripte za automatizirano slanje više poruka»). **The reading applied:** the copying clause names no reading robot and is read at its narrowest; one person reading adverts for their own use copies nothing elsewhere.
