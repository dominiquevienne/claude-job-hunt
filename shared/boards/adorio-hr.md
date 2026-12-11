# Board adapter — Adorio, oglasi za posao (`www.adorio.hr`, Croatia): shipped as `adorio_hr.py` — **an aggregator of career sites: 25 adverts of the 7 165 it states, because its pager and its advert pages are refused in writing**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.adorio.hr -->
<!-- script: adorio_hr.py -->
<!-- countries: HR -->
<!-- terms-read: forbids-automation · https://www.adorio.hr/uvjeti.php · 2026-12-11 -->
<!-- terms: forbids-automation · article 2.8 · 2026-12-11 -->
<!-- content: measured · **`adorio_hr.py list`, 2026-12-10 20:55:20Z, exit 0: 25 adverts on the one open page, 25 emitted, 0 unreadable; the site states «7.165 oglasa za posao»** · 2026-12-10 -->
<!-- witness: the site's own total, 7 165 at 20:54Z and 6 823 at 08:40Z the same day; the open route reaches 25 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher limits reading to a person's own search in its terms of use, article 2.8, and names the programs that go round it:

> «Svako drugo pretraživanje i vađenje podataka kojim se zaobilazi redovna procedura ulaska u zaštićenu bazu podataka web servisa (putem programa za brzo vađenje velikog broja podataka u kratkom vremenskom intervalu i sl.), predstavlja povredu zaštićenog prava za što se odgovara materijalno, kazneno i/ili prekršajno»

In English: any other search and extraction of data that goes round the regular way into the protected database (by programs that extract a large number of data quickly in a short time, and the like) breaches a protected right, with civil, criminal or administrative liability.

<https://www.adorio.hr/uvjeti.php>, read 2026-12-11. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the article first says that the content is available only through an individual user's search and only for the amount such a search gives.

**The reading:** the first reading, on 2026-12-10, missed this article and said that no clause was about automated reading. A run
here sends one request to one open page, which is neither quick nor large, so the clause can be read the other way. When a
reading has to be argued, the restrictive one applies (`shared/reading-terms.md`).

**Off by default.** Until the user writes `boards.adorio-hr.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `adorio_hr.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. What follows was measured before the sentence was found (#2273).

## What was measured

**What it is:** a Croatian aggregator of adverts found on employers' own career sites.

**The rules leave one page open.** `robots.txt` is two lines for everyone: `Disallow: /*?`, the pager and every search,
and `Disallow: /oglas-za-posao/`, every advert. So a run sends one request, to `/poslovi`, and reads the 25 newest
adverts. **The run line says how many the site states and that the others stay unread.**

The pages of employers and of trades are not refused by those lines. Rebuilding the list through them would defeat what
the lines say, so it is not done. The refusals bind every route, a browser tab included.

**The terms:** <https://www.adorio.hr/uvjeti.php>, articles 2.3 and 2.4: storing or
copying is for personal use only («osim za osobnu uporabu»), never commercial.

**The row:** title, employer, place, posting day, and `employer_site`, the career site the card names. **That site is the
source, with its own rules**: prefer its own adapter when there is one, and never add the two counts. `url` is the
advert's page on Adorio, which the user can open and this script never does.

**No closing date is given.** The card says «prije 6 dana»: the posting day is worked out from it.

**Never emitted:** the extract printed on the card, a contact.
