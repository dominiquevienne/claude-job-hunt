# Board adapter — BJemploi (`www.bjemploi.com`, Benin, #2935): a job board that lists every current offer on one server-rendered page, with recruiter, place and dates; `bjemploi.py` reads that page

<!-- verified: 2026-12-26 -->

<!-- hosts: www.bjemploi.com -->
<!-- script: bjemploi.py -->
<!-- countries: BJ -->
<!-- terms-read: personal-use · https://www.bjemploi.com/cupc · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:15:46Z, 908 B): `*` refuses `/thsari.php`, `/hannou.php`, `/iiko.php`, `/wouri/`, `/evenements/`, `/sourori/`, `/assassou/`, `/tierce_app/`, `/fouskoki/`, which named link-preview bots (Twitterbot, facebookexternalhit, TelegramBot, WhatsApp, …) may read; `/emplois-annonces.html` and `/annonce-details-<n>.html` permitted with `certain: True`, no `Crawl-delay`. `/emplois-annonces.html` (2026-12-26 02:06:45Z, 71 246 B, md5 65b38ab224e2): «14 annonces en ligne», 14 offer blocks, each with recruiter, place, category, sector, publication and closing dates; no pager. Places: Mali 3, Bénin 2, Tchad 2, and one each in Côte d'Ivoire, Burkina Faso, Sénégal, Togo, Nigeria, Soudan, Niger. The only page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — «14 annonces en ligne» against the 14 blocks on the same page · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Benin named it «à
construire», with no card and no issue. BJemploi belongs to a family of sites on one template
(`nigeremploi.com`, `bfemploi.com`, `mlemploi.com` are linked in its footer); only
`www.bjemploi.com` is read here. **Its offers are West African, not only Beninese**: 2 of 14 were
placed in Benin on 2026-12-26, so `country` is null on every record and the place is carried.

## What the script reads

`/emplois-annonces.html`, once: the page lists every offer it states.

- **Each block becomes one record:** the title, the recruiter (`employer`), the place, the
  contract category, the sector, `posted` from «Publiée le DD/MM/YYYY» and `closes` from the
  closing date DD-MM-YYYY.
- **`url`** is the block's link `annonce-details-<n>.html`, and the ledger id is its number.
- An offer whose closing date is before today (UTC) is not emitted, and the summary counts it.
  The description is never read. An e-mail address or a telephone number in a title is withheld
  and declared.
- **Partial runs (exit 6):** a block with no link or no title, or fewer blocks than the page
  states. A page with no block is a misreading.

## Terms of use

*Read 2026-12-25 17:16:21Z* on `/cupc` («Conditions d'utilisation et politiques de
confidentialité»): «La reproduction partielle ou totale des pages Web du site BJemploi.com à une
autre utilisation que personnelle est strictement interdite.» No clause names automated access.
The result is `personal-use`: a user reads for their own search, and every record names its
source. (The #949 reading filed it as `no-clause`; both are ON, and this is the narrower name.)
