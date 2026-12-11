# Board adapter — Praca.pl (`www.praca.pl`, Poland): shipped as `pracapl.py` — the served list and its 172 pages: **8 483 emitted, linking 13 056 advert pages of the 13 264 offers the site states**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.praca.pl -->
<!-- script: pracapl.py -->
<!-- countries: PL -->
<!-- terms-read: no-clause · https://www.praca.pl/regulamin.html · 2026-12-10 -->
<!-- content: measured · **`pracapl.py list`, 2026-12-10 07:32:21–07:38:06Z, exit 0: 8 483 emitted over 172 pages, linking 13 056 advert pages; 112 repeats of an id, 2 of them fuller and kept instead; 0 set aside, 0 undated, 0 misread, 0 unread; the home page states 13 264 offers** · 2026-12-10 -->
<!-- witness: the home page's «Zobacz wszystkie 13 258 ofert» (2026-12-10 07:17:08Z; 13 262 to 13 264 in the runs), which counts each region of a card as one offer · 2026-12-10 -->

**The rules:** Claude-User falls under `*`, which allows the list, its pages and the adverts and
writes no `Crawl-delay`. `/api/`, `/apply/`, `/localization/`, `/employer/` and the account paths are
disallowed and never asked. No challenge was met.

**Terms of use:** <https://www.praca.pl/regulamin.html> and the version of 2026-11-06 it links (PDF, 31 pages), read 2026-12-10
13:28:04Z and 13:28:22Z. Nothing on automated access. The site's footer restricts copying: «Powielanie, drukowanie, kopiowanie
lub rozpowszechnianie w jakikolwiek sposób materiałów zawartych na stronach Praca.pl jest zabronione.» So no advert text is
kept or republished; a record holds the facts a match needs and the address.

**The route:** `/oferty-pracy.html`, then `/oferty-pracy_N.html` to the last page the pager names
(172 on 2026-12-10), about 50 cards a page, newest first. Past the end the site answers 200 with «Nie
znaleźliśmy ofert pracy», which the adapter reads as the end. A page with neither a card nor that
sentence is unread, named, and the run exits 6. 2 s between requests; about six minutes.

**One card can stand for several regions.** A card for one place links one advert page; a card for
several («3 regiony») links one page per region, up to 30. The record keeps the regions in `place`
and their pages in `region_urls`; `url` is the first. This is why the site's total is far above the
cards emitted. A featured card («Oferta tygodnia») can show one region of an advert whose ordinary
card, pages later, lists them all, so the fuller card of an id wins.

**One walk is not quite the whole list.** The pages move while they are read. Two walks of
2026-12-10 (07:18:43–07:24:29Z and 07:26:11–07:31:56Z) kept 8 552 and 8 495 distinct cards out of
about 8 590 places, and 93 cards of the first were on no page of the second. The run line prints the
repeats as the most that can have slipped. The rest of the gap to the site's total is not explained.

**The record** comes from the card: title, employer, place as shown, country, working mode, salary
as shown, `updated`, URL. No advert page is opened.

- **Other countries met** on cards, beside Poland: DE, NL, FR, SE, AT, DK, CH, GR, BE, GB, NO, BG, IN, EE, IE. Some rest on two or three adverts.
- **`country`** is read from the card's own label («Polska, podlaskie, Białystok», «Niemcy, Emden»).
  A card for several regions names towns and no country: `country` is None and counted (990 of 8 483,
  11.7 %, in the 07:32Z walk). Each region's advert page does name it.
- **`updated` is the day the card shows**, not the first posting: the site renews adverts. An advert
  shown «14 dni temu» on 2026-12-10 says `datePosted` 2026-11-11 on its own page. The oldest card of
  the list was 15 days old. `--max-age` (default 60) applies to that day.
- **No deadline** on the card. The advert page has one (`validThrough`); it is not read.
- **`employer`** is None where the site masks it as «Klient portalu Praca.pl» (1 030 of 8 483).
- `salary_as_shown` is empty on 82.6 % of the records: the other cards show no salary.

**Never emitted:** the card's teaser text and the employer pages (`…,firma.html`). Tenders, grants,
«looking for work» and adult-content adverts are set aside on an explicit title only, because the
list carries no category; the runs met none. A person's name can still come through inside a title or
as the name of a one-person firm.
