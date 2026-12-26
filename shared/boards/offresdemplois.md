# Board adapter — Offresdemplois.bj (`www.offresdemplois.bj`, Benin, #2936): a small board whose home page is its list of latest offers; `offresdemplois.py` reads that page

<!-- verified: 2026-12-26 -->

<!-- hosts: www.offresdemplois.bj -->
<!-- script: offresdemplois.py -->
<!-- countries: BJ -->
<!-- terms-read: none-found · https://www.offresdemplois.bj/ · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:15:50Z, 24 B): `User-agent: *` with an empty `Disallow:`, no `Crawl-delay`. Home page (2026-12-25 17:26:50Z, 58 275 B, md5 7db3f337b6c5): «Voir les offres par pays: Benin (13)», 13 offer cards with 13 distinct `/liste_details/<id>` links, all «Pays de travail: Benin», published 2026-10-25 to 2026-12-15, closing 2026-12-25 to 2027-01-04; 3 titles cut with «...». The only page read; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the per-country count «Benin (13)» against the 13 cards on the same page · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Bénin named it «à
construire», with no card and no issue. The home page is the list: the pilot ruled on 2026-12-26
(question Q-g) that the root may serve as the list. The board is small: 13 offers on the day it
was read.

## What the script reads

`/`, once.

- **Each card becomes one record:** the title, `posted` («Publier le»), `closes` («Date dépôt
  de dossier»), the country («Pays de travail»: Benin → BJ, any other country carried as
  `country_name`), and the link `/liste_details/<id>`. The id is the ledger key.
- **Titles:** the page cuts long titles with «...». Such a record says `title_truncated: true`,
  and the full title is on the offer's page, which the adapter does not read. No employer is on
  the card.
- **Closing dates:** an offer whose closing date is before today (UTC) is not emitted.
- An e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** a card with no link or no title, or fewer cards than the
  per-country counts add up to. A page with no card is a misreading.

## Terms of use

None found (Q96). The site links «A propos», «Contact», «Se connecter» and «Inscription», and no
terms page. A web search on 2026-12-25 found none either. Under the owner's Q96 (2026-12-24),
terms searched for and not found let the adapter ship.
