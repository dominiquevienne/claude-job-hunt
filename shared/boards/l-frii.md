# Board measurement — YOP L-FRII (`yop.l-frii.com`): a West African news site with its own «Offres d'Emplois» section, kept apart from tenders, scholarships and internships — **refused to our client (429 ×2, Cloudflare), served in a tab**

<!-- verified: 2026-12-09 -->

<!-- hosts: yop.l-frii.com -->
<!-- script: none -->
<!-- countries: BF -->
<!-- terms-read: competing-use · https://yop.l-frii.com/cgu/ · 2026-12-12 -->
<!-- content: indeterminate · **our client: an advert URL named in search results, 429 ×2, 162 B, the same md5 7f44c7691673 both times (19:27:31Z, 19:27:55Z), `server: cloudflare`, a bare nginx «429 Too Many Requests» page, not a challenge; the guard's `robots.txt` read also answered 429 (`no-rules-429`, an absence of rules under #283). ONE tab `navigate` on that advert (bound 0): served, no interstitial; it redirected to the root slug. The site's own menu writes `/offres-emploi/`, `/appels-offres/`, `/bourses-etudes/`, `/offres-stages/` as separate sections. A SECOND tab `navigate` on `/offres-emploi/` (pilot, 2026-12-09; no click): «Offres d'Emplois – YOP L-FRII», served, no interstitial; **24 posts in the page's own listing (`main.site-main`), all dated 2026-12-09**; an `<a>` pager written by the page, `/offres-emploi/page/N/`, up to **3769**; sidebar headlines (football) sit outside the listing and are not posts of the section. The list is server-rendered HTML; the page also declares `/feed/` and `/wp-json/` (WordPress), which we did not call** · 2026-12-09 -->
<!-- witness: none — the section states no total; 3769 pages × 24 is a page count, not a count of live offers · 2026-12-09 -->

**What it is:** a news and opportunities site («YOP L-FRII») that files job offers in a section of
their own. Search results show it carrying Burkina Faso notices (ABBEF, the Swiss cooperation programme,
the energy ministry, PREGOLS). **Its scope is regional, not national**: the 24 posts of 2026-12-09 name employers across West Africa
and international NGOs (SUNU Assurances Vie Niger, CARE Bénin-Togo, AfricaRice, UNICEF, PAM…), and one
post can cover several posts and countries. `countries: BF` is the measured advert, not the site's scope.

**Measured 2026-12-09, level 5 for Burkina Faso.** See `content:`. Tenders, scholarships and
internships are other sections of the site. **They are never mixed with job offers.**

**Route (validated by the pilot, 2026-12-09; #2058):** `/feed/` also answered 429 (162 B, md5
7f44c7691673, 19:34:23Z), so it is browser only. the data address is the listing's own HTML pager, so
the route is browser only (our client gets 429). Posts carry their date in the title. The pager's depth
(3769) is an archive: anything past its deadline is counted apart, never emitted. A post for N
positions is one row with N as a field.

**Never:** tenders, scholarships, internships, sign-in, any attempt past a refusal.

## What the terms of use say

Read on 2026-12-12, in a tab: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«L’utilisateur s’engage à ne pas perturber le fonctionnement du site, contourner ses protections, extraire massivement
ses données ou réutiliser ses contenus à des fins commerciales sans autorisation.» No robot is named. **The reading
applied:** one person reading for their own search extracts nothing en masse and reuses nothing commercially.
