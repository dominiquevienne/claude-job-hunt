# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/ml/emploi`, Mali): the directory's jobs section — «1 035 résultats» on 2026-12-09, 5 open; adapter `goafrica.py --country ml` (#1930)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: ML -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **5 open adverts emitted of 23 read, 16 expired and 2 undated not emitted** — `goafrica.py jobs --country ml`, 2026-12-09 11:28:14–11:29:01Z; the list states «1 035 résultats» (every advert ever posted); the newest, `job-23677`, posted 2026-12-09, closes 2026-12-11; the walk stopped after 10 expired in a row · 2026-12-09 -->
<!-- witness: «1 035 résultats» on `/ml/emploi`, and each advert's own JSON-LD `validThrough` · 2026-12-09 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline-ml.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**The same adapter as Niger, Gabon, Congo and Djibouti (#1572, #1803).** Mali's section
surfaced in the search for ANPE Mali (#1928). Its address `/ml/emploi` follows the site's own
form, and was read before being added: 200 at 11:28:00Z, 30 cards on page 1, all under
`/ml/emploi/job-<id>-`.

**Live, 11:28:14–11:29:01Z:** 1 list page and 23 advert pages read; **5 open emitted**; 16
expired and 2 without a deadline, none emitted; 0 unreadable.
- The walk stopped on the adapter's rule of that day, 10 expired adverts in a row: the list is ordered
  by posting date, not by deadline.
- Mali's adverts close fast. The newest, posted the day of the run, closes two days later.

«1 035 résultats» counts every advert ever posted, so it is not a count of open ones.

## The walk's stop rule changed, 2026-12-09 (#1957)

Until 2026-12-09 the walk stopped after 10 expired adverts in a row. Two full walks the same
day showed that rule losing open adverts behind runs of expired ones (Guinea: 76 open, the old
rule stopped at 14). **The walk now stops at the first list card whose «Posté le» is more than
180 days old** (`--days N` widens it). Remeasured under it, `goafrica.py jobs --country ml`,
17:07:16–17:07:50Z, exit 0: 5 open advert(s) emitted; the first advert of the list (newest first), job-23677, posted 2026-12-09, closing 2026-12-11. The list states 1035 résultats (every date); 1 list page(s), 16 advert page(s) read: 9 expired, 2 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-19936, 2026-05-12), a window of 180 days.
