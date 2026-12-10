# Board adapter — infoPraca (`www.infopraca.pl`, Poland): shipped as `infopraca.py` — the list cut by its own region filter, each region walked to the end of its pager, work abroad included: **15 537 emitted of 15 556 stated, 16 set aside as too old**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.infopraca.pl -->
<!-- script: infopraca.py -->
<!-- countries: PL DE NL AT BE CH NO DK FI IS SE FR AE GB LI CY -->
<!-- terms-read: no-clause · https://www.infopraca.pl/regulamin · 2026-12-10 -->
<!-- content: measured · **`infopraca.py list`, 2026-12-10 07:39:00–08:08:10Z, exit 0: 872 pages of 17 regions, 0 unread; 15 561 cards, 15 553 distinct adverts next to the 15 556 the site states; 15 537 emitted, 16 set aside as not updated since 2026-10-11, 781 repeats counted, 140 with no country established. Country of the emitted: PL 12 827, DE 1 373, NL 809, AT 152, BE 75, CH 66, NO 27, DK 22, FI 11, IS 10, SE 9, FR 8, AE 3, GB 3, LI 1, CY 1.** · 2026-12-10 -->
<!-- content: measured · **the whole list without the region filter, 2026-12-10 07:18:39–07:37:14Z: 555 pages, 9 990 cards, 10 748 distinct adverts of the 15 544 stated on page 1; page 556, which the pager names, redirects to 555; the oldest update shown is 2026-11-26** · 2026-12-10 -->
<!-- witness: «15544 oferty pracy» on `/praca`, 2026-12-10 07:16:18Z; the 17 counts of the region filter on the same page add up to 15 544 · 2026-12-10 -->

**The rules:** one `*` group (409 B, read 2026-12-10 07:16:16Z). It refuses `/admin/*`,
`/candidate/*` and `/employer/*`, and states no `Crawl-delay`. `/praca`, its pager, its region filter
and the adverts are allowed. The apply link (`/candidate/…`), the sign-in pages and the employer
packages are never asked for.

**Terms of use:** <https://www.infopraca.pl/regulamin>, read 2026-12-10 13:28:02Z. Nothing on automated access, robots or
copying the adverts.

**The route:** `/praca` serves 18 cards a page, and **its list serves nothing beyond 10 000 cards, which
it says nowhere**: walked whole, it ends at page 555 with about 4 800 stated adverts never shown. The
page's own region filter (16 voivodeships and «zagranica», abroad) cuts the list into parts that are
each far below that limit; the adapter reads `/praca` once for that filter, then walks
`/praca?pg=N&rg=<region>` for each. A region that would state more than 10 000 is reported as cut.

**A card can carry several adverts:** «Zobacz więcej lokalizacji» lists the same post in other places,
each with its own id and page. Each is emitted with its own id, URL and place. The employer, title,
update day, working time and pay shown once on the card are given to all of them.

**The record:** title, employer, place as shown, country, working time, pay as shown, day of the last
update; `posted` and `closes` only for the adverts the page also describes in a `JobPosting`, which is
the first 10 of a region's page 1. For all the others the list gives no publication day and no closing
day: both fields are empty on 99.3 % of the records of that run. `salary` is empty on 84.9 %: those cards
show no pay.

**The country is read from the place, never from the `JobPosting`:** the site writes
`addressCountry: PL` on an advert whose place is «Niemcy, zagranica» (advert 18343438, read
2026-12-10 07:17:39Z). A voivodeship gives PL. Abroad, the country named in the place gives its code.
«Berlin, zagranica» names no country, «Holandia / Dania, zagranica» names two, and «Niemcy,
zachodniopomorskie» contradicts itself: those leave `country` empty, and are counted in the run line.

**The 60-day window is on the last update**, and it agrees with the site: its own filter «Ostatnie 60 dni»
(last 60 days) stated 15 528 of 15 544, 16 fewer, and the run set 16 aside. An advert published in August and refreshed yesterday is
emitted, as the site shows it.

**Not carried:** the card's description, and the «call» and WhatsApp badges. The card names no contact.
**What can still slip through:** an employer that is a person trading under their own name, and
whatever an employer writes in a title.

**Set aside by title, and counted** (none on 2026-12-10)**:** a title that opens with a tender, a grant or «szukam pracy», or
that names an adult offer. A franchise or agency contract (the site's category «Franczyza / Własny
biznes / Startup») is emitted: the list does not give the category of most adverts.
