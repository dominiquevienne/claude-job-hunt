# Board adapter — Adorio, oglasi za posao (`www.adorio.hr`, Croatia): shipped as `adorio_hr.py` — **an aggregator of career sites: 25 adverts of the 7 165 it states, because its pager and its advert pages are refused in writing**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.adorio.hr -->
<!-- script: adorio_hr.py -->
<!-- countries: HR -->
<!-- terms-read: personal-use · https://www.adorio.hr/uvjeti.php · 2026-12-10 -->
<!-- content: measured · **`adorio_hr.py list`, 2026-12-10 20:55:20Z, exit 0: 25 adverts on the one open page, 25 emitted, 0 unreadable; the site states «7.165 oglasa za posao»** · 2026-12-10 -->
<!-- witness: the site's own total, 7 165 at 20:54Z and 6 823 at 08:40Z the same day; the open route reaches 25 · 2026-12-10 -->

**What it is:** a Croatian aggregator of adverts found on employers' own career sites.

**The rules leave one page open.** `robots.txt` is two lines for everyone: `Disallow: /*?`, the pager and every search,
and `Disallow: /oglas-za-posao/`, every advert. So a run sends one request, to `/poslovi`, and reads the 25 newest
adverts. **The run line says how many the site states and that the others stay unread.**

The pages of employers and of trades are not refused by those lines. Rebuilding the list through them would defeat what
the lines say, so it is not done. The refusals bind every route, a browser tab included.

**The terms:** <https://www.adorio.hr/uvjeti.php>, read on 2026-12-10: no clause on automated reading, but storing or
copying is for personal use only («osim za osobnu uporabu»), never commercial.

**The row:** title, employer, place, posting day, and `employer_site`, the career site the card names. **That site is the
source, with its own rules**: prefer its own adapter when there is one, and never add the two counts. `url` is the
advert's page on Adorio, which the user can open and this script never does.

**No closing date is given.** The card says «prije 6 dana»: the posting day is worked out from it.

**Never emitted:** the extract printed on the card, a contact.
