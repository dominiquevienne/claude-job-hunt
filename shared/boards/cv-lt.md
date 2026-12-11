# Board adapter — CV.lt (`www.cv.lt`, Lithuania): shipped as `cvlt.py` — **a general board: 1 267 adverts stated and 1 267 read to the last page, each with its closing date, which is on the advert and not on its card**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.cv.lt -->
<!-- script: cvlt.py -->
<!-- countries: LT -->
<!-- terms-read: no-clause · https://www.cv.lt/terms-of-use · 2026-12-10 -->
<!-- content: measured · **`cvlt.py list --full`, 2026-12-10 20:46:19–21:30:24Z, exit 0: 51 list pages to the last, 1 267 adverts opened, 1 267 emitted, every one with its closing date and its day of publication, 0 past the closing date, 0 shown twice, 0 unread. Default sample, 20:42:51–20:46:19Z: 100 of 100 emitted. `--full --no-open`, 20:41:10–20:42:51Z: 1 267 cards, 151 with a closing date** · 2026-12-10 -->
<!-- witness: the site's own total, «Rastų skelbimų skaičius: 1267», equal to the 1 267 adverts read · 2026-12-10 -->

**What it is:** one of Lithuania's general boards. It is not CV Market (`cvmarket-lt.md`), which is off.

**The rules:** `robots.txt` refuses `/login*` and the PDF of a CV, nothing else. 2 s between requests.

**The route:** `/jobs` states the total and shows 25 cards a page. Each page writes the addresses of others
(`?start=25`…); the walk takes the nearest one ahead and composes none.

**The closing date** («Galioja iki») is on the advert's page, so each advert is opened. **The site writes it in two
ways**, «2027.01.09» and «17/12/2026», each on about half of the adverts. A reader of the first alone found 594 adverts «without a
date» that all had one; and the first 100 hid it, 70 of them being one employer's. A third way would be counted as
unread. The advert's title ends with its day of publication.

**The card** gives an age («prieš 6 d.») or, in the last five days, what is left: «liko 5 d.» counts today. The 151
closing dates worked out from it all agreed with their adverts.

**The default is a declared sample of 4 pages**, about 100 requests and three and a half minutes. `--full` opens every
advert (about 45 minutes). `--no-open` reads the cards alone, 51 requests with `--full`: `closing_date_read`
is false and `closes` is null, except in an advert's last five days.

**One employer can fill the first pages:** IKI, a grocer, held 69 of the first 100 adverts, one per shop. None is
merged. Over the whole list it held 134 of the 1 267.

**The record:** id, title, employer, place, the salary as shown with its two bounds and its kind (gross or net), remote
and hours as written, both dates. `country` is LT unless the place is another country's name (on the whole list: 9
in Latvia, 1 in Germany) or «Užsienyje», abroad, which leaves it null (6).

**The sitemap is not read.** It held 1 269 addresses for 1 260 stated on the morning of 2026-12-10; the difference was
not explained, and the list agrees with the total.

**Terms:** <https://www.cv.lt/terms-of-use>, read on 2026-12-10: no clause on robots, scraping or automated access,
and no sum of money.

**Never:** the advert's text, which the page loads apart; a contact; an account; a CV.
