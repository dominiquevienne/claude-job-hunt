# Board measurement — ilan.gov.tr (`www.ilan.gov.tr`, Turkey): the official notices portal (Basın İlan Kurumu) — **an application shell; 3 of its 4 declared sitemaps answer 404**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ilan.gov.tr -->
<!-- script: none -->
<!-- countries: TR -->
<!-- content: indeterminate · **`/` (200, 7 966 B, 07:19:42 UTC) is an Angular shell; 3 of the 4 sitemaps its rules declare answer 404 (07:20:36–07:21:03 UTC). No list was read** · 2026-12-10 -->
<!-- witness: none — nothing but the shell was read · 2026-12-10 -->

**What it is:** The press-advertising agency's portal of official notices. Staff recruitment is one category among tenders, court and property notices.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- Only the recruitment category would be read; everything else is set aside.
- The next measure is one real tab on the page's own link to that category.

## The tab, after the HTTP read

The home page states «Kamu-Akademik Personel (157)» and links it. **The address `/ilan/tum-ilanlar/personel-alimi`, opened
directly, ignores the category**: it shows all 28127 notices, land sales first (08:13:51 UTC). The category has to be reached
by the page's own link; that list was not read yet. No route.

**Ticket:** #2129 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
