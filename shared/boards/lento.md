# Board adapter — Lento.pl (`www.lento.pl`, Poland): shipped as `lento.py` — the site's own «Dam pracę» (I offer work) section alone, 780 pages of it; 27 288 adverts read of 27 293 stated, 13 784 emitted

<!-- verified: 2026-12-10 -->

<!-- hosts: www.lento.pl, lento.pl -->
<!-- script: lento.py -->
<!-- countries: PL -->
<!-- terms-read: no-clause · https://www.lento.pl/regulamin.html · 2026-12-10 -->
<!-- content: measured · **the whole section walked 2026-12-10 07:22:56–07:49Z, exit 0: 780 pages of 780, 0 unread, 27288 distinct adverts next to 27293 stated; 13784 emitted, 13502 older than 60 days, 2 looking for work, adult content counted apart 0, doubtful 162; of the emitted, 4020 without an address and 1249 without an established country. The counts are the shipped code's on the bodies of that walk; the walk itself ran a slightly earlier version (same 13784), and the shipped code ran live on pages 1–5 at 07:49:10Z, exit 0** · 2026-12-10 -->
<!-- witness: the page's own «Znaleziono ogłoszeń (27293)» and its pager's end, 780 · 2026-12-10 -->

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
decode it and makes no address up: the record has `url` null and `listed_on`, the town-and-category
list its card links, and the run line counts them.

**The record**, from the card: title, employer, place, category, employment, salary as shown, posted
day. The posted day is the one the site shows, and a renewal moves it; it carries no year, so it is
read as the latest such day. No deadline is stated, so `--max-age` (60 days) applies. The category is
read from the link under the place, because the card's first tag repeats one category on every card of
a page (all «Produkcja» on page 1). A promoted card has no such link: its category is null.

**Fields often empty (of 13784):** employment 34 %, salary 30 %, address 29 %, employer 15 %. The
cards of the second block carry no employment tag and often no salary.

**Country:** the place is the Polish town an advert is filed under, even for a job in Austria. The
record takes the country the title names; else `PL` if the site files the advert outside «Praca za
granicą» and the title shows no euro or franc pay and no international haul; else null. A foreign city
named without its country, in another category, can still come out as `PL`.

**Adult content (pilot's decision, 2026-12-09):** counted apart and never emitted when the title is
explicit, because it is not what the plugin is for and such adverts are a known abuse vector on
classifieds. One such advert was on page 1 at 07:16Z (a casting call, kept as a test fixture) and was no
longer in the section at 07:22Z, hence the 0 above. A title that only may be (hostess, dancer, club, masseuse) is emitted with `doubtful`
true and counted.

**Not carried:** the excerpt and the advert page (not opened), telephones and e-mails in the title or
employer (scrubbed and declared), and an employer field that reads as a private person's name (null,
`employer:name` in `withheld_fields`). **What can still slip through:** a person's name inside a title
or a trading name, and a person's name the adapter's list of first names does not hold. Further places
an advert lists («+1 lokalizacja») are not carried.

## What the terms of use say

Read on 2026-12-10, at the address in this card's header, in a tab: the whole page was searched.

It holds no clause on automated access, on copying or on artificial intelligence.
