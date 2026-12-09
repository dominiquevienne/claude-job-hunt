# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/ml/emploi`, Mali): the directory's jobs section — «1 035 résultats» on 2026-12-09, 5 open; adapter `goafrica.py --country ml` (#1930)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: ML -->
<!-- content: measured · **5 open adverts emitted of 23 read, 16 expired and 2 undated not emitted** — `goafrica.py jobs --country ml`, 2026-12-09 11:28:14–11:29:01Z; the list states «1 035 résultats» (every advert ever posted); the newest, `job-23677`, posted 2026-12-09, closes 2026-12-11; the walk stopped after 10 expired in a row · 2026-12-09 -->
<!-- witness: «1 035 résultats» on `/ml/emploi`, and each advert's own JSON-LD `validThrough` · 2026-12-09 -->

**The same adapter as Niger, Gabon, Congo and Djibouti (#1572, #1803).** Mali's section
surfaced in the search for ANPE Mali (#1928). Its address `/ml/emploi` follows the site's own
form, and was read before being added: 200 at 11:28:00Z, 30 cards on page 1, all under
`/ml/emploi/job-<id>-`.

**Live, 11:28:14–11:29:01Z:** 1 list page and 23 advert pages read; **5 open emitted**; 16
expired and 2 without a deadline, none emitted; 0 unreadable.
- The walk stopped on the adapter's rule of 10 expired adverts in a row: the list is ordered
  by posting date, not by deadline.
- Mali's adverts close fast. The newest, posted the day of the run, closes two days later.

«1 035 résultats» counts every advert ever posted, so it is not a count of open ones.
