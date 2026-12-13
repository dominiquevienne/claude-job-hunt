# Board measurement — Oglasnik (`oglasnik.hr`, Croatia): the classifieds site EURES names for Croatian job offers — **the declared client gets a Cloudflare challenge (403 «Just a moment...»), a real browser tab is served `/ponuda-poslova` directly (200, no interstitial): «Prikazujemo 36 od 36», one page**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: oglasnik.hr, www.oglasnik.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- terms-read: personal-use · https://oglasnik.hr/info/uvjeti-koristenja · 2026-12-13 -->
<!-- content: measured · **«Prikazujemo 36 od 36» stated by `https://oglasnik.hr/ponuda-poslova` in a real browser tab, 12:10:40–12:11:20 UTC — the document answered 200 itself (`navigate`, 0 redirect), no interstitial and no widget; 36 adverts `/ponuda-poslova/<slug>-oglas-<n>`, one page. The declared client still gets 403 «Just a moment...» twice at 12:11:42Z (5 531 / 5 533 B, md5 moving)** · 2026-12-08 -->
<!-- content: indeterminate · **`http://www.oglasnik.hr/ponuda-poslova` (the address EURES gives) redirects to `https://oglasnik.hr/ponuda-poslova`, 403 ×2 (5 532 / 5 533 B, md5 moving, `server: cloudflare`), «Just a moment...» — a JavaScript challenge. The 377-byte rules file opens the path to `*`, certain** · 2026-12-07 -->
<!-- witness: the list's own «Prikazujemo 36 od 36» · 2026-12-08 -->
<!-- route: browser · 36 · 2026-12-08 -->
<!-- witness: none read · 2026-12-07 -->

## The browser is served the job list directly

**Read for #1448, 2026-12-08 12:10:40–12:11:42 UTC.**

```
our declared client  /ponuda-poslova   403 ×2 «Just a moment...»   12:11:42Z
                     5 531 / 5 533 B, md5 moving — a Cloudflare challenge
a real browser       /ponuda-poslova   200 on the document itself (navigate, 0 redirect)
                     no interstitial, no widget
                     «Prikazujemo 36 od 36» — 36 adverts, one page
                     adverts  /ponuda-poslova/<slug>-oglas-<n>
```

- **Bound 1** — the rules are open to us on `/ponuda-poslova` (certain).
- **Bound 2** — the challenge stands in front of the CLIENT; the tab was served
  at once. Nothing was solved, clicked or bypassed. **A tab that ever shows the
  challenge is recorded as such, and the sweep stops there.**

### The recipe a sweep follows

1. Open `https://oglasnik.hr/ponuda-poslova` in the user's browser (the guard
   on that exact path first). **If the page shows «Just a moment...» or a
   checkbox, stop: `checked_run.py browser oglasnik-hr --antibot`.**
2. Read «Prikazujemo <a> od <b>» — `<b>` is the witness.
3. Each advert is a link `/ponuda-poslova/<slug>-oglas-<n>`; read the title,
   the field, the contract and the place from the card. Follow the pager while
   it names another page (one page on 2026-12-08).
4. Pass the distinct adverts read as `--listed` and `<b>` as `--witness`.

**Not established**: what an advert page adds (none was opened).
**Found by the Croatia search of #1372 (a country never searched) — the
hosts the country page already named first, then two searches — measured
2026-12-07 06:10–06:12 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1372; no
composed host names. *A measurement, not an adapter.*

```
_robots.allowed('oglasnik.hr', '/ponuda-poslova')   open, certain
GET http://www.oglasnik.hr/ponuda-poslova           403 ×2 via oglasnik.hr «Just a moment...»
```

A challenge is consigned, never defeated (borne 2); a tab next.

## What the terms of use say

Read on 2026-12-13, in a tab (our client gets a Cloudflare challenge on the home page), in Croatian: the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in the page's language too) were searched, then their paragraphs read.

«Uvjeti korištenja» (terms of use): the publisher will bar users who «kopiraju sadržaje objavljene na Web stranicama te ih objavljuju na drugom mediju oglašavanja ili koriste u komercijalne svrhe» (copy the content and publish it in another advertising medium or use it commercially); article 11 forbids copying the content in whole or in part without written approval. No robot is named. **The reading applied:** a clause on copying that names no robot is read at its narrowest.
