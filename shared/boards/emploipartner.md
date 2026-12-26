# Board adapter — EmploiPartner (`www.emploipartner.com`, Algeria, #2930): an Algerian job board whose search page loads its offers in the browser; `emploipartner.py` reads the offers listed in its declared jobs sitemap

<!-- verified: 2026-12-26 -->

<!-- hosts: www.emploipartner.com -->
<!-- script: emploipartner.py -->
<!-- countries: DZ -->
<!-- terms-read: no-clause · https://www.emploipartner.com/fr/conditions-d-utilisation · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:12:20Z, 129 B, md5 2f6108466ad5): `*` refuses only `/uploads/`; `Sitemap: https://www.emploipartner.com/sitemap.xml`. `/fr/jobs/search` (2026-12-26 02:06:17Z, 121 729 B, md5 17d4a7794a7d): React Router page, no offer in the HTML («plus de 3000 offres» in its description). `sitemap.xml` (2026-12-26 03:41:22Z, 476 B): an index of `sitemap.static`, `sitemap.jobs`, `sitemap.companies`, `sitemap.blog`. `sitemap.jobs.xml` (03:41:34Z, 40 876 B, md5 9eb2b479d0f1): **300** offers `/fr/jobs/<id>/<slug>`, `lastmod` 2026-12-22 to 2026-12-24 — a round number, likely the newest only. **No adapter run** · 2026-12-26 -->
<!-- witness: none on the same quantity — the sitemap states no total; the search page's «plus de 3000 offres» is the board's own claim, against 300 listed · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Algérie named it «à
construire». The search page fetches its offers in the browser. The pilot ruled (Q-c,
2026-12-26) that the sitemap declared in `robots.txt` may be read, with CVs filtered out.

## What the script reads

`sitemap.xml`, then each `sitemap.jobs*.xml` it names: two requests, paced at 2 s.

- **Each offer address `/fr/jobs/<id>/<slug>` becomes one record**, kept once; the id is the
  ledger key. Any other address (a CV, a company) is never emitted.
- **The title comes from the address:** the sitemap carries no title, so it is the slug in
  words, without accents, with the trailing counter the site adds to repeated slugs dropped. The
  record says `title_from_address: true`. `lastmod` is carried as `changed`, not as a
  publication date. No employer is known.
- **Scope:** 300 offers on 2026-12-26 against «plus de 3000» claimed. The file likely holds
  only the newest offers.
- **Partial runs (exit 6):** a jobs sitemap that fails, or an entry that is not an offer
  address. An index with no jobs sitemap, or an empty one, is a misreading.

## Terms of use

*Read 2026-12-25 17:13:59Z* on `/fr/conditions-d-utilisation`: article 9 forbids unauthorised
«reproduction, distribution ou exploitation» of the content. No clause names automated access.
The result is `no-clause`. Records carry no content beyond the address and a title read from it.
