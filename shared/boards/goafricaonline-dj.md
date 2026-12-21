# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/dj/emploi`, Djibouti): the directory's jobs section — «2 résultats» on 2026-12-08, none open; adapter `goafrica.py --country dj` (#1803)

<!-- verified: 2026-12-08 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: DJ -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **2 résultats, 0 open today** — `goafrica.py jobs --country dj` at 17:11:25Z read the 2 advert pages: both expired; the newest, `job-21811`, posted 2026-08-20, closed 2026-09-19. A zero is the section's state, not a failure (#1398, as Gabon) · 2026-12-08 -->
<!-- witness: «2 résultats» on `/dj/emploi`, and each advert's own JSON-LD `validThrough` · 2026-12-08 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline-dj.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**The same adapter as Niger and Gabon (#1572).** Djibouti's section was found in the site's
own menu of 21 country sections, read on `/cg/emploi`. It was not composed. Two adverts in
the section's whole history is a thin section; the run says so every time.

## The walk's stop rule changed, 2026-12-09 (#1957)

Until 2026-12-09 the walk stopped after 10 expired adverts in a row. Two full walks the same
day showed that rule losing open adverts behind runs of expired ones (Guinea: 76 open, the old
rule stopped at 14). **The walk now stops at the first list card whose «Posté le» is more than
180 days old** (`--days N` widens it). Remeasured under it, `goafrica.py jobs --country dj`,
17:07:12–17:07:16Z, exit 0: 0 open today — the first advert of the list (newest first), job-21811, posted 2026-08-20, closing 2026-09-19. A zero is the section's state, not a failure. The list states 2 résultats (every date); 1 list page(s), 1 advert page(s) read: 1 expired, 0 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-17672, 2026-03-12), a window of 180 days.
