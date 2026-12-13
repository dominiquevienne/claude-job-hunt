# Board measurement — ilan.gov.tr (`www.ilan.gov.tr`, Turkey): the official notices portal (Basın İlan Kurumu) — **159 public and academic recruitment notices, read in a real tab, 12 a page**

<!-- verified: 2026-12-13 -->

<!-- hosts: www.ilan.gov.tr -->
<!-- script: none -->
<!-- countries: TR -->
<!-- terms-read: personal-use · https://www.ilan.gov.tr/kullanim-kullanim-kosullari · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:38:18 UTC: the home page's own link «Kamu-Akademik Personel» leads to a list that states «Toplam 159 ilan»; pages 1 and 2 hold 12 notices each, none in common** · 2026-12-10 -->
<!-- content: indeterminate · **`/` (200, 7 966 B, 07:19:42 UTC) is an Angular shell; 3 of the 4 sitemaps its rules declare answer 404 (07:20:36–07:21:03 UTC). No list was read** · 2026-12-10 -->
<!-- witness: none — nothing but the shell was read · 2026-12-10 -->
<!-- route: browser · 150 · 2026-12-13 -->

**The terms**, read on 2026-12-10 at 18:32Z: databases and lists may not be copied, processed or distributed; information is viewed for non-commercial purposes only (§§ 3, 5). No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**What it is:** The press-advertising agency's portal of official notices. Staff recruitment is one category among tenders, court and property notices.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- Only the recruitment category would be read; everything else is set aside.
- The next measure is one real tab on the page's own link to that category.

## The tab of 2026-12-10

**The recipe.** Open the home page, click «Kamu-Akademik Personel», read the cards, follow the numbered pager.

- **Never open `/ilan/tum-ilanlar/personel-alimi` directly**: it ignores the category and shows all 28127 notices, land sales first.
- One notice recruits for several posts: the number is a field, never adverts.
- Corrections and exam calls share the category: count them apart.

## 2026-12-13: the request that carries the list (#2129)

**Read by `code` in a real tab, 19:17:53Z, navigation only, no challenge.** The rules (19:16:56Z, 306 B) refuse only `/*tebligat`.

- **The home page's «PERSONEL ALIMI» link goes to `/ilan/tum-ilanlar/personel-alimi?ats=5`**, which states «150 ilan»: 12 notices a page and a «Sonraki sayfa» (next page) link. The `ats=5` the page writes is what applies the category. The bare path, without it, is the one that shows every notice (2026-12-10, above).
- **The list is loaded by `POST https://www.ilan.gov.tr/api/api/services/app/Ad/AdsByFilter`** (200), after `GET …/Filter/GetAllFiltersOfSet?setIdAdType=5`.
- Host and path are recorded; nothing was replayed. **It is a POST of a filter, and this project never POSTs a filter form**, so the route stays the browser. An HTTP route on that call would need a decision first.

**Ticket:** #2129 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
