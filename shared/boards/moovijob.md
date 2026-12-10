# Board measurement — Moovijob (`www.moovijob.com`, Luxembourg): the best-known private board of the country — **the declared client gets a Cloudflare challenge (403 «Just a moment...»), a real browser tab is served WITHOUT A CLICK: the list `/offres-emploi/jobs-luxembourg` states «4464 résultat(s)», 30 adverts a page, 149 pages**: a browser route

<!-- verified: 2026-12-08 -->

<!-- hosts: www.moovijob.com -->
<!-- script: none -->
<!-- countries: LU -->
<!-- terms-read: personal-use · https://www.moovijob.com/page/informations-legales/conditions-generales-dutilisation · 2026-12-10 -->
<!-- content: measured · **«4464 résultat(s)» stated by `/offres-emploi/jobs-luxembourg` in a real browser tab, served without a click and without any challenge widget (only Cloudflare's passive `/cdn-cgi/challenge-platform/scripts/jsd/main.js` in the page), 11:57:50–11:58:25 UTC; the list shows 30 adverts `/offres-emploi/<employer>/<slug>`, and pages by path `/offres-emploi/jobs-luxembourg/page-N` up to `page-149`. The declared client still gets 403 «Just a moment...» at 11:57:38Z (5 485 B ×2, md5 moving)** · 2026-12-08 -->
<!-- content: indeterminate · **`/` 403 ×2 (5 482 / 5 481 B, md5 c66b6f5c753d / 879b076c6426, moving), `server: cloudflare`, title «Just a moment...», ten `cf_chl` markers — a JavaScript challenge, not a written refusal: the 2 320-byte rules file has one `*` group refusing administrative and event paths only, and `_robots.allowed('www.moovijob.com', '/')` → open, certain** · 2026-12-07 -->
<!-- witness: the list's own «4464 résultat(s)» · 2026-12-08 -->
<!-- route: browser · 4464 · 2026-12-08 -->
<!-- witness: none read — a search engine reports «5 229 offres» as the title of the root; reported, not measured · 2026-12-07 -->

## The browser is served the list without a click

**Read for #1424, 2026-12-08 11:57:38–11:58:25 UTC.**

```
our declared client  /                          403 ×2 «Just a moment...»   11:57:38Z
                     5 485 B, md5 moving — a Cloudflare challenge
a real browser       /                          served, no challenge widget
                     /offres-emploi/jobs-luxembourg   «4464 résultat(s)»
                     30 adverts a page  /offres-emploi/<employer>/<slug>
                     pager  /offres-emploi/jobs-luxembourg/page-2 … page-149
```

- **Bound 1** — the rules are open to us on the list and its pages
  (`_robots.allowed`, certain).
- **Bound 2** — the challenge stands in front of the CLIENT. The tab carried
  only Cloudflare's passive script (`/cdn-cgi/challenge-platform/scripts/jsd/`),
  **no widget, no interstitial**; nothing was solved, clicked or bypassed. A tab
  that ever shows the challenge is recorded as such, and the sweep stops there.

### The recipe a sweep follows

1. Open `https://www.moovijob.com/offres-emploi/jobs-luxembourg` in the user's
   browser (the guard on that exact path first). **If the page shows «Just a
   moment...» or a checkbox, stop: `checked_run.py browser moovijob --antibot`.**
2. Read the stated «<n> résultat(s)» — the witness.
3. Each advert is a link `/offres-emploi/<employer>/<slug>` (30 a page); read
   the title and the employer from the card. Follow
   `/offres-emploi/jobs-luxembourg/page-N` to the last page the pager names.
4. Pass the distinct adverts read as `--listed` and the stated count as
   `--witness`.

**Not established**: what an advert page adds (none was opened).
**Found by the Luxembourg search of #1379 (a country never searched), measured
2026-12-07 05:39–05:42 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1379:
three searches naming the public service and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('www.moovijob.com', '/')   open, certain
GET https://www.moovijob.com/              403 ×2 «Just a moment...» (Cloudflare challenge)
```

**A challenge is neither a refusal nor a permission.** The rules open the board
to `claude-user`; the transport asks for JavaScript. Whether a tab is served
without a challenge (as `sudancareers.md` and `emploiguinee.md` were) is the
next measure — a tab next, never a solver.
