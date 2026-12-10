# Board measurement — MarocAnnonces, offres d’emploi (`www.marocannonces.com`, Morocco): the jobs section of a classifieds site — **11 381 offers stated, 4 163 in its sitemap, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.marocannonces.com -->
<!-- script: none -->
<!-- countries: MA -->
<!-- content: measured · **`/categorie/309/Emploi/Offres-emploi.html` (200, 08:23:20 UTC) states «11 381 d'Offres emploi»; pages 1 and 2 give 22 and 20 ids, none in common; the sitemap holds 4 163 of that section, the 42 included** · 2026-12-10 -->
<!-- witness: the site's 11 381 against the sitemap's 4 163; the gap is not explained · 2026-12-10 -->

**What it is:** A Moroccan classifieds site, in no card and no issue before.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Only `/309/Offres-emploi/` is read**: job seekers' own notices, internships and personal notices share the sitemap and are never opened.
- `validThrough` is about 180 days after the posting, probably automatic: judge by `datePosted`.
- The employer is often «confidentiel». Telephones stand in the text: never emitted.

**Ticket:** #2215 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
