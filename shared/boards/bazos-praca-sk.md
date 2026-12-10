# Board adapter — Bazoš Práca (`praca.bazos.sk`, Slovakia): shipped as `bazospraca.py` — **the jobs section of a classifieds site; people offering their own work, night clubs and massage are counted apart by the notice's own words, and no contact leaves: 6 261 notices read, 5 754 emitted**

<!-- verified: 2026-12-10 -->

<!-- hosts: praca.bazos.sk -->
<!-- script: bazospraca.py -->
<!-- countries: SK -->
<!-- terms-read: no-clause · https://www.bazos.sk/podmienky.php · 2026-12-10 -->
<!-- content: measured · **`bazospraca.py list`, 2026-12-10 08:37:59–08:43:12Z, exit 0: 157 pages, 6 261 distinct notices, 0 unreadable; 5 754 emitted; set aside 443 by people who offer their own work, 13 night-club or erotic, 51 massage, 0 older than 60 days, 0 whose address spells a contact.** Of the 5 754: 1 139 for work abroad (73 of them «Česká republika»), 2 417 promoted, 2 with a telephone withheld · 2026-12-10 -->
<!-- witness: the list's own «z 6 264» against 6 261 distinct notices read in five minutes, on a list that moves · 2026-12-10 -->

**What it is:** the jobs section of the Slovak classifieds site. Firms, agencies and private people write
their own notices; nobody sorts them.

**The rules:** the group `*` refuses the search parameters, `/ad-phone.php`, `/ad-mail.php` and the site's
forms. The list and its written pages are open. We present ourselves as Claude-User. 2 s between requests.

**The route:** the list and its own «Ďalšia» link, 40 notices a page, about five minutes for the whole board.
`--max-pages N` reads less. **A notice's own page is never opened**: what it adds is the full text, and the
advertiser's name and telephone.

**What is not a vacancy is counted apart, by the notice's own words** (the title and the card's excerpt, never
a first name):
- people who offer their own work: «Hľadám prácu», «vodič hľadá brigádu», «Ponúkam svoje služby», «Hľadáme
  zákazky». An employer's «Hľadám na dlhodobú brigádu spoľahlivého…» stays.
- night clubs, escort, erotic work.
- massage. Most are tantra parlours, a few are a spa's or a hairdresser's: `--with-massage` emits them, with
  `kind: "massage"`.

**No contact leaves.** There is no employer field: the board has none, only a person or a nickname. Titles and
the pay field are scrubbed, and `withheld_fields` says so. One notice of the run had a telephone typed in the pay
field. The other mark is a title whose misspelt date range reads as a number: withheld in doubt. A notice
whose web address spells a contact is counted and not emitted.

**The record:** id, title, URL, town and postcode, pay as shown («5 600 €», «V texte», «Dohodou»), date,
`promoted`, `abroad`. «Zahraničie 123 45» gives `abroad: true`, a null country and no postcode.

**Dates:** no closing date. The oldest card read was dated 2026-10-11, sixty days before. A promoted notice
shows the day's date, whatever its age; «Platí do» ends the promotion, not the vacancy.

**Not established:** how many notices that use none of these words are still not vacancies; the real age of
the promoted ones; whether a private person's name stands in some title, which no expression can tell.
