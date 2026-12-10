# Board adapter — Störf.is (`www.storf.is`, Iceland): shipped as `storf_is.py` — an aggregator of Icelandic vacancies; 309 adverts emitted of 315 stated, each with its source

<!-- verified: 2026-12-10 -->

<!-- hosts: www.storf.is, storf.is -->
<!-- script: storf_is.py -->
<!-- countries: IS -->
<!-- terms-read: no-clause · https://www.storf.is/skilmalar · 2026-12-10 -->
<!-- content: measured · **`storf_is.py list`, 2026-12-10 07:51:33–07:52:48Z, exit 6: 309 emitted over 37 pages, 309 distinct adverts read, the site states 315; 0 closed, 0 older than 60 days without a deadline, 0 pages unread** · 2026-12-10 -->
<!-- witness: the front page's own totals, 313 newest + 2 promoted, the «315 laus störf» it shows · 2026-12-10 -->

**What it is:** «Öll atvinna og störf auglýst á einum stað», an aggregator. Of the 309 adverts, 2 are
its own. The others link their source: island.is 115, jobs.50skills.com 63, reykjavik.is 32,
hafnarfjordur.umsokn.is 14, www.vestfirdir.is 13, www.hagvangur.is 7 and 31 other hosts.

**The rules:** `robots.txt` names Claude-User with `Allow: /`, and `*` is `Allow: /` too. `gate()` asks
them, then refuses every path but `/`, `/sitemap.xml`, `/flokkur/<category>` and
`/landssvaedi/<region>`. **Never asked:** `/go/<slug>` (the site's frame around another host's page),
the sign-up and posting pages, the advert pages, any data address.

**Terms of use:** <https://www.storf.is/skilmalar>, read 2026-12-10 13:28:05Z. Nothing on automated access. One clause restricts
copying: «Allt efni og viðmót á vefnum Störf.is er verndað af ákvæðum höfundalaga og er dreifing efnis og eintakagerð óheimil nema
með samþykki stjórnar.» So no advert text is kept or republished; a record holds the facts a match needs and the address.

**The route:** the pages are server-rendered Next.js and carry their adverts as data. The front page
holds the 24 newest and the promoted ones. Each category page holds its whole category, each region
page its whole region, and the sitemap declares 29 and 7 of them: 37 pages, about 75 s. An advert is in
several of them and leaves once.

**Six adverts are stated and not read**, so the run ends 6. The category pages alone gave 303, the
region pages 6 more. An advert with neither a category nor a region is on no page this adapter reads
once it has left the front page. The site's total may also count the 2 promoted ones twice. Neither is
established.

**The record:** title, employer, town, area, categories, creation day, deadline, and `url`, the advert
at its source as the site links it. `aggregated_from` is that host, null when the advert is the site's
own. Empty on the 309: town 66, area and country 22, deadline 15, categories 6. An advert past its
deadline is counted and never emitted; one without a deadline is kept 60 days from its creation
(`--max-age`).

**Country:** `IS` when every region the advert names is Icelandic, else null. An advert that names no
region has no country, even when its employer is plainly Icelandic.

**Duplicates with boards we already read are kept, and marked when the link proves it:** `same_as` is
`island-is:<id>` on 114 and `hagvangur:<slug>` on 7, read in the advert's own link. No match is looked
for by title, so none is uncertain.

**Not carried:** the description (it names people) and `applyEmail`, declared in `withheld_fields`. What
can still slip through is a person's name written in a title.
