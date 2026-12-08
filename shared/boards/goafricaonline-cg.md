# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/cg/emploi`, Congo-Brazzaville): the directory's jobs section — «15 résultats» on 2026-12-08, none open; adapter `goafrica.py --country cg` (#1803)

<!-- verified: 2026-12-08 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: CG -->
<!-- content: measured · **15 résultats, 0 open today** — `goafrica.py jobs --country cg` at 17:10:55Z read the 15 advert pages: 4 expired (`validThrough` before today), 11 declaring no deadline (not emitted, their openness unknown); the newest, `job-23125`, posted 2026-10-28, closed 2026-11-30. A zero is the section's state, not a failure (#1398, as Gabon) · 2026-12-08 -->
<!-- witness: «15 résultats» on `/cg/emploi`, and each advert's own JSON-LD `validThrough` · 2026-12-08 -->

**The same adapter as Niger and Gabon (#1572):** it reads the adverts still open, newest
first, and stops after 10 expired in a row. Congo's section was found in the site's own
menu of 21 country sections, read on `/cg/emploi`. It was not composed.
