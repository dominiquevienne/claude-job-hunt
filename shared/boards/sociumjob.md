# Board adapter — SociumJob (`sociumjob.com`, Senegal): «Trouvez un job en Afrique» — a Dakar HR platform (Socium), shipped as `sociumjob.py` on 2026-12-08 (#783): **its own sitemap lists 124 adverts, each read through its JobPosting**; the list the browser loads from Firebase is not needed. The measure of 2026-09-20 below is kept as it was written

<!-- verified: 2026-09-20 -->

<!-- hosts: sociumjob.com -->
<!-- script: sociumjob.py -->
<!-- countries: SN -->
<!-- terms-read: forbids-automation · https://sociumjob.com/pages/cgu · 2026-12-10 -->
<!-- content: measured · **2026-12-08: `sociumjob.py` reads the 124 `/jobs/<slug>-<id>` of the 890 `<loc>` of `sociumjob.com/sitemap.xml`; `search --since 2026-11-01` read 19 of 19 JobPosting (02:47:32–02:48:12Z) — Abidjan 9, Dakar 5, Brazzaville 3.** Earlier: **the root (200, 1 977 779 B, md5 8f705f1e41a2 / e49101fda26e — a rendered element moves) is a Nuxt app whose front carries «Les dernières offres sur le marché»: five `/jobs/<slug>-<id>` ads (SETER «Conducteur de trains», CDD, Dakar, 20/09/2026; three of the Bureau Organisation et Méthodes, Dakar, 19/09/2026), partner companies with «N offres publiées» (1, 1, 4, 13); `/jobs` (200, 421 836 B, 12:24 UTC) renders filters (Pays, Contrat, Secteurs) and «Chargement en cours…» — the list is fetched by the app; no JobPosting; `_robots.allowed('sociumjob.com','/jobs')` → open, certain. Listed on #765 (Côte d'Ivoire) by the 2026-09-04 inventory; every ad measured is in Dakar — `countries: SN` by the measure, the «Pays» filter says the board reaches further** · 2026-09-20 -->
<!-- witness: none — no total stated; the front's «N offres publiées» are per company · 2026-09-20 -->
<!-- terms: forbids-automation · article 5 «Propriété intellectuelle et intégrité du Site» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 5 «Propriété intellectuelle et intégrité du Site»:

> «Utiliser des logiciels ou procédés manuels pour copier nos pages web ou pour enregistrer ou collecter les informations sur ces pages sans le consentement exprès préalable et écrit de la Société»

In English: using software or manual processes to copy the site's web pages, or to record or collect the information on them, without the company's prior written consent.

Scope: it names software that copies pages or collects what is on them, not robots by that word; another line of the same article limits repeated and systematic extraction only beyond normal private use.

<https://sociumjob.com/pages/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.sociumjob.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `sociumjob.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**2026-12-10 (#2167) — an advert without a `validThrough` and posted more than 60 days ago is no
longer emitted** (`--max-age`), only counted; one whose `validThrough` is ahead is kept whatever its
age. Live run 08:22:29Z, 15 of 130 adverts: 11 older, 4 emitted.

**Named in the Atlas inventory of 2026-09-04 (#147), never carded; measured
for #765 on 2026-09-20 12:23–12:25 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** *A measurement, not an
adapter.*

```
_robots.allowed('sociumjob.com', '/')   open
GET https://sociumjob.com/       200 ×2 — the front, 5 latest ads (Dakar), per-company counts
GET https://sociumjob.com/jobs   200 — a shell, «Chargement en cours…», a Pays filter
```

The adapter's first line: the call the app makes for `/jobs` (a browser's network panel), replayed with its own parameters — with the `Pays` filter, which would settle `countries:` by the measure; the ad `/jobs/<slug>-<id>`.

## Shipped 2026-12-08 — `sociumjob.py` (#783)

**The list call was never needed.** The front is Nuxt over Firebase (logos on `firebasestorage.googleapis.com`, project `sociumjob-prod`), and its list is loaded by the browser; the host's own **`/sitemap.xml`** (187 134 B, not declared) lists 890 `<loc>`, of which **124 `/jobs/<slug>-<13-digit id>`**, each with a `<lastmod>` from 2022 to December 2026. The five adverts of the home page are all among them. No Firebase host is touched.

**Each advert carries a JSON-LD JobPosting**: title, employer, town, `datePosted`, `validThrough`, contract as written («CDI», «CDD / Temporaire»). **`addressRegion` and `addressCountry` are database ids** (`65df328d…`), so `country` is `None`: the board is Dakar's, its adverts are Abidjan, Dakar, Brazzaville, Pointe-Noire, Saint-Louis.

**Expired adverts stay in the sitemap.** Those past their `validThrough` are skipped and counted (`--with-expired` emits them, flagged). **Older ones carry no `validThrough` at all** — the 2023 «Administrateurs Systèmes» still shows «Postuler» — and are emitted with `closes: null`, counted as undated, up to `--max-age` days after their `datePosted` (60 since 2026-12-10, #2167). **No total is stated anywhere.**

The rules are Cloudflare's managed file: `*` `Allow: /` (`Content-Signal: search=yes,ai-train=no,use=reference`), `ClaudeBot` refused, `Claude-User` not named → `*` governs us. No `Crawl-delay`; 2 s are ours.

