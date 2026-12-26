# Board adapter — TonJob (`tonjob.net`, DR Congo, #2949): a job board for the DRC and French-speaking Africa whose list is server-rendered as job cards; `tonjob.py` reads the list page

<!-- verified: 2026-12-26 -->

<!-- hosts: tonjob.net -->
<!-- script: tonjob.py -->
<!-- countries: CD -->
<!-- terms-read: no-clause · https://tonjob.net/cgu · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:19:48Z, 116 B): `/` open, refusing `/admin/`, `/api/` and `/_next/`; `/offres` permitted with `certain: True`, no `Crawl-delay`. `/offres` (2026-12-26 02:29:17Z, 78 672 B, md5 659f157fca44): «Offres d'emploi (7 résultats)», 7 `job-card` articles and 7 offer links, all with a company, the country tag «RD Congo», a contract tag (CDD 4, Stage 2, Consultant 1) and an expiry line (2026-12-27 to 2027-01-28); no pager. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — «7 résultats» against 7 cards on the same page · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page DR Congo named it «à
construire», with no card and no issue. The site offers country filters for ten more
French-speaking countries; on 2026-12-26 every offer was in the DRC, so only CD is declared.

## What the script reads

`/offres`, once (no pager at 7 offers; a page that states more than it shows is partial).

- **Each card becomes one record:** the title, the company (`employer`), the country from the
  country tag («RD Congo» → CD; an unknown tag is carried as `country_name`), the contract tag,
  the place, the sector and `closes` from the expiry line.
- **The expiry line** has a year only in «Expire le 28 janvier 2027»; «Expire dans 5 jours · 31
  décembre» and «Expire demain · 27 décembre» take the year that puts the day between yesterday
  and a year from today (UTC). An offer whose expiry is before today is not emitted.
- **`url`** is the card's link `/offres/<slug>`, and the ledger id is the slug.
- No description is carried. An e-mail address or a telephone number in a title is withheld and
  declared.
- **Partial runs (exit 6):** a card with no link or no title, or fewer cards than the page
  states. A page with no card is a misreading.

## Terms of use

*Read 2026-12-25 17:27:47Z* on `/cgu`: § 5 «Toute reproduction ou exploitation non autorisée est
interdite.» No clause names automated access. The result is `no-clause`: a user reads for their
own search, and every record names its source.
