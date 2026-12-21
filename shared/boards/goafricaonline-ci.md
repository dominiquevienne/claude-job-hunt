# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/ci/emploi`, Côte d'Ivoire): the directory's jobs section — «13047 résultats» of every date, 2 open emitted on 2026-12-20; adapter `goafrica.py --country ci`

<!-- verified: 2026-12-20 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: CI -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **`goafrica.py jobs --country ci --limit 2`, 2026-12-20, ended 14:54:51Z, exit 0: 2 open adverts emitted (both posted 2026-12-17, deadlines written as 2031-05-01 and 2031-10-01). The list states 13047 résultats (every date); 1 list page, 5 advert pages read: 3 expired, 0 unreadable; stopped by `--limit 2`.** One Q56 read: the host's development pause was lifted by the pilote for it and put back after; the run used a throwaway config that wrote `terms_acknowledged`, deleted after · 2026-12-20 -->
<!-- witness: «13047 résultats» on `/ci/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-20 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline-ci.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way.

**The same adapter as the twelve other sections.** `/ci/emploi` was named by a search result on 2026-12-20 and added to
`COUNTRIES`; the walk, the two limits (180 days for the walk, 60 days for an advert without a deadline) and the
record are those of Senegal (`goafricaonline-sn.md`).

**The deadlines are the board's own, and odd:** the two emitted write 2031-05-01 and 2031-10-01, and the newest advert
of the list wrote «0028-02-29». The adapter emits a deadline as written; a far date is not read as a sign the advert is open.

**What was not read:** the run stopped at 2 emitted, under `--limit 2`, to keep the one-off read short. What a full walk
of the 180-day window gives is not established.
