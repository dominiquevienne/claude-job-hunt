# Board — Offre Emploi Madagascar (`offre-emploi-madagascar.com`, Madagascar): **the server looks like a frozen static copy of a WordPress site** (archive timestamp 2024-03-21, `/feed/` 404); the date of its adverts is not established, and no reader is written (#2929)

<!-- verified: 2026-12-26 -->

<!-- hosts: offre-emploi-madagascar.com, www.offre-emploi-madagascar.com -->
<!-- script: none -->
<!-- countries: MG -->
<!-- terms-read: none-found · https://offre-emploi-madagascar.com/ · 2026-12-26 -->
<!-- content: measured · **`robots.txt` 200, 80 B, md5 ba377eaf36fc (2026-12-25 17:12:16Z): `*` open, one sitemap. The declared `sitemap.xml` 200, 222 B, md5 4446d227295a (2026-12-26 08:14:30Z) lists one URL, the root. The home page 200, 79 164 B (2026-12-25 17:26:25Z), read only for a terms link: its asset links carry the archive timestamp `20240321043531`, its stylesheet links hold unrendered `<?php echo get_template_directory_uri(); ?>`, and the only date in it is 2018-10-19. `/feed/`, linked by that page, 404, 289 B, md5 33ec44322b50, Apache's default page (2026-12-26 08:15:59Z).** No advert opened · 2026-12-26 -->
<!-- witness: none — no list was read for its adverts, and no feed exists to date them · 2026-12-26 -->
<!-- route: none · the server looks like a frozen static copy (archive timestamp 2024-03-21, the WordPress feed it links answers 404); the date of the adverts is not established · 2026-12-26 -->

**Named «à construire» by the Madagascar country page; measured by `code` for #2929 on 2026-12-25 and 2026-12-26, with the
declared client (`bin/fetch-body.py` as Claude-User, `hote-libre` before each request), one read per address.**

## Terms: none found

Searched for on 2026-12-25 and 2026-12-26. The footer names «Conditions Générales», but the home page links no terms, legal or
privacy page (150 links read), and the declared sitemap lists only the root. A web search found nothing on the host's own domain.
Only a script of the WP Legal Pages plugin is loaded, and it links no page. Under Q96 that is `none-found`.

## Why there is no reader

- The home page loads WordPress plugins and themes, but from `/assets/www.offre-emploi-madagascar.com/wp-content/…`, and some of
  its links carry the archive timestamp `20240321043531` (2024-03-21 04:35:31). Its stylesheet links hold PHP source that was
  never executed.
- The WordPress feed it links, `/feed/`, answers Apache's default 404. A live WordPress site serves its feed.
- The only date in the home page body is 2018-10-19.

These are signs of a static copy frozen around 2024-03-21, not a proof. **The date of the adverts is not established**: the
feed was the agreed way to date them, and it is absent. A reader on such a copy would hand the user adverts years old, so none is
written. **Not a verdict that the host is closed** (that is the owner's to validate): the host is not probed further, and the
issue stays open without a dated remeasure (pilot, 2026-12-26).

Madagascar's other boards: `portaljob-madagascar.md`, `asako.md`, `expat-com.md`.
