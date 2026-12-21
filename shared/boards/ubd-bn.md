# Board adapter — Universiti Brunei Darussalam, «Career Opportunities» (`ubd.edu.bn`, Brunei): the national university's academic and non-academic posts — **7 adverts in its job sitemap on 2026-12-21, 6 open and emitted**

<!-- verified: 2026-12-21 -->

<!-- hosts: ubd.edu.bn -->
<!-- script: ubd_bn.py -->
<!-- countries: BN -->
<!-- terms-read: none-found · https://ubd.edu.bn/ · 2026-12-21 -->
<!-- content: measured · **`ubd_bn.py list`, 2026-12-21 18:14:03–18:14:14 UTC, exit 0: 7 adverts in `jb-job-sitemap.xml`, 7 opened, 6 emitted, 1 set aside (no closing date, posted more than 60 days ago), 0 unread** · 2026-12-21 -->
<!-- witness: none — the list page is filled by a script and states no count; the sitemap held 7 · 2026-12-21 -->

**What it is:** the job board of Universiti Brunei Darussalam, the country's national university and one of its larger public employers. It lists research assistants, lecturers and staff posts (some in Malay: «Juruteknik Makmal Kanan», «Penolong Pegawai Perpustakaan»). It is reached from the root's own «Career Opportunities» link (`/about/career-opportunities/`). No card or issue named this host before. Issue #2678, from the coverage pass of 2026-12-21: Brunei had one adapter (`jobcentrebrunei.md`), and `jobsbrunei.md` is blocked.

**Rules** (2026-12-21 18:11:56Z, `bin/fetch-body.py`, as Claude-User): 200, 192 B. The `*` group refuses `/wp-admin/` and one plugin file only, and declares `Sitemap: https://ubd.edu.bn/sitemap_index.xml`. The job paths are open. No `Crawl-delay`: the pace is the reader's, one page at a time.

**Terms:** none found. The root (200, 316 598 B, 18:12:09Z) links no terms, privacy or disclaimer page. Its footer says only «© 2026 Universiti Brunei Darussalam. All Rights Reserved».

## The adapter

- **The route.** The list page is a WordPress job board filled by a script. The sitemap index the rules file declares names `jb-job-sitemap.xml`, which holds the `/job/<slug>/` addresses. Each advert page carries a `JobPosting` (`title`, `datePosted`, `validThrough`, `employmentType`), read by the shared `_adverts` reader.
- **Newest first**, by the sitemap's `lastmod`: the slugs carry no number to sort by.
- **The key** is `ubd-bn:<post id>`, the WordPress id the posting states in its `identifier` (`…?post_type=jb-job&p=26888`). It falls back to the slug when no id is stated.
- **The unit** (faculty, centre or institute) is what the posting gives as `jobLocation.address`. It is a unit of the university, not a place, so it goes to `tags`; when it names the university itself, it is dropped.
- **Closed adverts:** one past its `validThrough` is set aside. One without a closing date and posted more than 60 days ago is set aside too: on 2026-12-21 that was «Chancellor's Scholar», posted in 2025.

**Tests:** `tests/test_ubd_bn.py`, on invented pages; no real advert is kept in the repository.
