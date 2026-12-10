# Board adapter — Lento.pl (`www.lento.pl`, Poland): shipped as `lento.py` — the site's own «Dam pracę» (I offer work) section alone, 780 pages of it; 9 764 emitted on its first 428 pages

<!-- verified: 2026-12-10 -->

<!-- hosts: www.lento.pl, lento.pl -->
<!-- script: lento.py -->
<!-- countries: PL, DE, NL, AT, BE, FR, CH, NO, DK, IE, ES, SE, IT, CZ, GB -->
<!-- content: measured · **walk in progress when this line was written: pages 1–428 of 780, fetched 2026-12-10 07:22:56–07:37Z and read by the committed code: 14976 distinct adverts, 9764 emitted, 5211 older than 60 days, adult content counted apart 0, doubtful 135; the site states 27292** · 2026-12-10 -->
<!-- witness: the page's own «Znaleziono ogłoszeń (27292)» and its pager's end, 780 · 2026-12-10 -->

**What it is:** a general Polish free-classifieds site. Its «Praca» heading has two sections of its
own: «Dam pracę» (`/praca/dam-prace.html`, offers) and «Szukam pracy» (`/praca/szukam-pracy.html`,
people looking for work). The sorting is the site's.

**The rules (read 2026-12-10 07:16:13Z, 802 bytes):** Claude-User falls under `*`, which refuses
`/*?hash=`, `/szukaj.html`, `/*?response` and the account pages, and allows the section and its
`?page=N`. No `Crawl-delay` for us; the adapter waits 2 s. After the rules, `gate()` refuses every
address that is not this section: **«Szukam pracy» is personal data and is never read.**

**The route:** `/praca/dam-prace.html`, then `?page=2` to the end the pager names. Cards are
server-rendered, 35 a page plus about three promoted ones that repeat from page to page.

**The list is two blocks, not one newest-first run.** Pages 1 to about 650 go back from the day of
the run to 19 January; then a second block starts again at the day before and goes back to 1 October.
A walk that stopped at its first page past the posting window would lose the second block, so the
adapter reads to the pager's end. Past the end the site serves its last page again (checked on
`?page=781`).

**Adverts without an address.** In the second block, and on the old cards of the first, the served
HTML writes no link to the advert, only an encoded id for the site's own script. The adapter does not
decode it and makes no address up: the record has `url` null and `listed_at`, the town-and-category
list its card links, and the run line counts them.

**The record**, from the card: title, employer, place, category, employment, salary as shown, posted
day. The posted day is the one the site shows, and a renewal moves it; it carries no year, so it is
read as the latest such day. No deadline is stated, so `--max-age` (60 days) applies. The category is
read from the link under the place, because the card's first tag repeats one category on every card of
a page (all «Produkcja» on page 1). A promoted card has no such link: its category is null.

**Country:** the place is the Polish town an advert is filed under, even for a job in Austria. The
record takes the country the title names; else `PL` if the site files the advert outside «Praca za
granicą» and the title shows no euro or franc pay and no international haul; else null. A foreign city
named without its country, in another category, can still come out as `PL`.

**Adult content (pilot's decision, 2026-12-09):** counted apart and never emitted when the title is
explicit, because it is not what the plugin is for and such adverts are a known abuse vector on
classifieds. A title that only may be (hostess, dancer, club, masseuse) is emitted with `doubtful`
true and counted.

**Not carried:** the excerpt and the advert page (not opened), telephones and e-mails in the title or
employer (scrubbed and declared), and an employer field that reads as a private person's name (null,
`employer:name` in `withheld_fields`). **What can still slip through:** a person's name inside a title
or a trading name, and a person's name the adapter's list of first names does not hold. Further places
an advert lists («+1 lokalizacja») are not carried.
