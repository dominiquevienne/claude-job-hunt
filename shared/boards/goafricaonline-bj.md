# Board adapter — GoAfrica, emploi (`www.goafricaonline.com/bj/emploi`, Benin): the directory's jobs section — «1 345 résultats» on 2026-12-09, 6 open; adapter `goafrica.py --country bj` (#1957)

<!-- verified: 2026-12-09 -->

<!-- hosts: www.goafricaonline.com, goafricaonline.com -->
<!-- script: goafrica.py -->
<!-- countries: BJ -->
<!-- terms-read: forbids-automation · https://www.goafricaonline.com/page/cgu · 2026-12-10 -->
<!-- content: measured · **`goafrica.py jobs --country bj`, 2026-12-09 16:51:53–17:00:18Z, exit 0: 6 open advert(s) emitted; the first advert of the list (newest first), job-23499, posted 2026-12-03, closing 2026-12-30. The list states 1345 résultats (every date); 9 list page(s), 241 advert page(s) read: 27 expired, 208 without a deadline (not emitted), 0 unreadable; stopped: the first card posted before 2026-06-12 (job-20246, 2026-06-10), a window of 180 days.** · 2026-12-09 -->
<!-- witness: «1 345 résultats» on `/bj/emploi` (every advert ever posted), and each advert's own JSON-LD `validThrough` · 2026-12-09 -->
<!-- terms: forbids-automation · the paragraph on extracting data from the site · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the paragraph on extracting data from the site:

> «l’utilisation de systèmes automatisés ou de logiciels pour extraire des données du Site, en particulier le contenu et la CVthèque (« capture de données d’écran » / « screen scraping / web scraping» notamment), à quelques fins que ce soit, commerciales ou non, est strictement interdite»

In English: using automated systems or software to extract data from the site, in particular its content and its CV database, for any purpose, commercial or not, is strictly forbidden.

Scope: one publisher and one text for its thirteen country sections (Benin, Burkina Faso, Burundi, Cameroon, Congo, Côte d'Ivoire, Djibouti, Gabon, Guinea, Mali, Niger, Senegal, Togo); it excepts those who hold a written licence.

<https://www.goafricaonline.com/page/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

**Off by default.** Until the user writes `boards.goafricaonline-bj.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `goafrica.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**The same adapter as Niger, Gabon, Congo, Djibouti and Mali** (#1957). The address
`/bj/emploi` was measured by ab with `fetch-body.py` before it was declared; the guard is `*`,
token `claude-user` (ClaudeBot is refused by its own group, which does not bind Claude-User).

**The walk (since 2026-12-09):** the list's cards newest first, each advert's own page read for
its `validThrough`, **stopping at the first card whose «Posté le» is more than 180 days old**
(`--days N` widens it). Only open adverts are emitted; an advert without a deadline is
emitted up to 60 days after its posting (`--max-age N`), and counted past that. «1 345 résultats» counts every advert ever posted, so it is not a count of open ones.

**The gap, measured by a full walk (15:53:59–16:3xZ, no bound): 16 open in 1 345.** The 180-day
window keeps 6 of them. **The 10 it leaves were all posted more than 180 days ago** (up to 595),
and declare closing dates between 2027 and 9999. They are left out by the declared window, not by
a guess. A user who wants them passes `--days`. 208 adverts inside the window declared no
deadline on 2026-12-09 and none was emitted. Since 2026-12-10 those posted at most 60 days ago are: 35 of the 41
emitted that day (`goafricaonline.md`).
