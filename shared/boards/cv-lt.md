# Board adapter — CV.lt (`www.cv.lt`, Lithuania): shipped as `cvlt.py` — **a general board: 1 265 adverts stated and 1 265 cards read to the last page; the closing date is on the advert, not on its card**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.cv.lt -->
<!-- script: cvlt.py -->
<!-- countries: LT -->
<!-- terms-read: no-clause · https://www.cv.lt/terms-of-use · 2026-12-10 -->
<!-- content: measured · **`cvlt.py list` (default sample), 2026-12-10 19:47:09–19:50:36Z, exit 0: 4 list pages, 100 adverts, all opened, 100 emitted (3 without a closing date), 0 past it, 0 unread. `cvlt.py list --full --no-open`, 19:53:31–19:55:12Z, exit 0: 51 list pages to the last, 1 265 cards, none shown twice, 0 unread; 1 114 emitted and 151 set aside, their card being older than 60 days and the advert not opened** · 2026-12-10 -->
<!-- witness: the site's own total, «Rastų skelbimų skaičius: 1265», equal to the 1 265 cards read · 2026-12-10 -->

**What it is:** one of Lithuania's general boards. It is not CV Market (`cvmarket-lt.md`), which is off.

**The rules:** `robots.txt` refuses `/login*` and the PDF of a CV, nothing else. 2 s between requests.

**The route:** `/jobs` states the total and shows 25 cards a page. Each page writes the addresses of others
(`?start=25`…); the walk takes the nearest one ahead and composes none.

**The closing date** («Galioja iki») is on the advert's page alone, so each advert is opened. Three adverts of the
first 100 gave none. The card gives an age («prieš 6 d.»): `posted` is worked out from hours and days, and stays null
for weeks and months, which name no day. `posted_as_written` keeps the words.

**The default is a declared sample of 4 pages**, about 100 requests and three and a half minutes. `--full` opens every
advert (about 45 minutes). `--no-open` reads the cards alone, 51 requests with `--full`: `closes` is null,
`closing_date_read` is false, and an advert whose card is older than 60 days is set aside although its date was not
read: use `--max-age` to keep those.

**One employer can fill the first pages:** IKI, a grocer, held 70 of the first 100 adverts, one per shop. None is
merged. Over the whole list it held 115 of the 1 114 emitted.

**The record:** id, title, employer, place, the salary as shown with its two bounds and its kind (gross or net), remote
and hours as written, both dates. `country` is LT unless the place is another country's name (on the whole list: 9
in Latvia, 1 in Germany) or «Užsienyje», abroad, which leaves it null (6).

**The sitemap is not read.** It held 1 269 addresses for 1 260 stated on the morning of 2026-12-10; the difference was
not explained, and the list agrees with the total.

**Terms:** <https://www.cv.lt/terms-of-use>, read on 2026-12-10: no clause on robots, scraping or automated access,
and no sum of money.

**Never:** the advert's text, which the page loads apart; a contact; an account; a CV.
