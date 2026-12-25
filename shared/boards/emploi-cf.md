# Board adapter — Emploi.cf (`www.emploi.cf`, Central African Republic): the country's node of the AfricaTalents network — shipped as `africatalents.py --host cf`, **«62 Offres d'emploi trouvées» on `/recherche-jobs-centrafrique`**, 25 a page, read against the count it states; the rules refuse `ClaudeBot` and `Claude-Web` by name and leave `*` open

<!-- verified: 2026-12-07 -->

<!-- hosts: www.emploi.cf, emploi.cf -->
<!-- script: africatalents.py -->
<!-- countries: CF -->
<!-- terms-read: forbids-automation · https://www.emploi.cf/conditions-generales-utilisation · 2026-12-10 -->
<!-- content: measured · **`africatalents.py jobs` read 62 of the 62 the list states, three pages, 2026-12-07 23:49:39Z.** Earlier the same day: **`/` 200 ×2 (72 159 B, md5 98b69467d8c5 / dcbe39540363), `server: cloudflare`, «Offres d´Emploi et Recrutement en Centrafrique | Emploi.cf», the AfricaTalents network banner. `/recherche-jobs-centrafrique` 200 ×2 (137 033 B, md5 c33823641d7b / 1174e6182ae2), «62 Offres d'emploi trouvées», 25 distinct `/offre-emploi-centrafrique…` links on page 1. Rules 5 179 B: `ClaudeBot` and `Claude-Web` named with `Disallow: /`, `Claude-User` not named, `*` open — `identity()` speaks as `claude-user` (a named refusal of ClaudeBot does not bind Claude-User). The country page had found the Cloudflare managed block on 2026-09-04** · 2026-12-07 -->
<!-- content-2026-12-24: access-refused · **a Cloudflare challenge to our client.** `bin/fetch-body.py` as Claude-User, under the pilote's lift of 08:04:59Z: `https://www.emploi.cf/robots.txt` 200, 2 676 B, md5 27b458791ef0 (08:05:19Z); `https://www.emploi.cf/recherche-jobs-centrafrique` **403, 5 503 B, md5 cbfb9cb511c7, titled «Just a moment...»** (08:05:29Z). Stopped at that 403; nothing defeated, no tab opened. The list was read over plain HTTP before, so this is a change on the host's side, not a reading fault. `africatalents.py` now names the challenge instead of a count · 2026-12-24 -->
<!-- witness: the list states «62 Offres d'emploi trouvées» · 2026-12-07 -->
<!-- terms: forbids-automation · § 3 «Code de bonne conduite» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 «Code de bonne conduite»:

> «ne pas recourir à l’utilisation de logiciels robot ou similaires»

In English: not to resort to robot software or the like.

Scope: the sentence is in the rules a registered candidate accepts; the text does not say whether it binds a reader without an account, so it is read strictly.

<https://www.emploi.cf/conditions-generales-utilisation>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.emploi-cf.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `africatalents.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**Found by the Central African Republic search of #1367 (a country never
searched) — the hosts the country page already named first, then a search —
measured 2026-12-07 07:40–07:42 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written on
#1367; no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.emploi.cf', '/')    open, certain (ClaudeBot refused by name, Claude-User not)
GET https://www.emploi.cf/recherche-jobs-centrafrique   200 ×2 — «62 Offres d'emploi trouvées»
```

Its siblings were read by a browser in September (`emploi-tg.md`: 130 against
131 stated); this node answers plain HTTP today.

## Shipped 2026-12-07 — `africatalents.py --host cf` (#1536)

**A network adapter with one node in its table.** The siblings (`emploi-tg.md`, `emploi-cm.md`, `emploisenegal.md`, `emploi-ci.md`) were read in a browser in September because the transport refused a plain client; this node served the declared client today, so `BOARDS` holds it alone. **A sibling joins the table when it is exercised over HTTP, never by analogy**, and an unexercised host is refused before any request.

**The rules.** `ClaudeBot` and `Claude-Web` get `Disallow: /`; `*` gets `Allow: /` with `Content-Signal: search=yes,ai-train=no,use=reference`. `Claude-User` falls under `*` (owner, 2026-09-07); fetching an offer for the user who asked is the `use=reference` the operator grants, and nothing is trained. **Correction 2026-12-08:** a second `*` group at the end of the file writes `Crawl-delay: 10` — the shipping note had read only the first group. `Pace` read it on every run; the 10 s were honoured, only the sentence was wrong.

**Run against the live host, 2026-12-07 23:49:39Z: three pages, 62 distinct of the 62 stated**, each with the recruiter by name, the date, education, experience, contract, regions and key skills. The card's description excerpt is free text and goes through the e-mail and telephone scrub (8+ digits, dates kept); none withheld that evening.

