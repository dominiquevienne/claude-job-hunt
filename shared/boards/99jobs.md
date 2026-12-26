# Board adapter — 99jobs (`99jobs.com`, Brazil, #2916): a Brazilian careers platform whose public search page carries its first offers; `ninetyninejobs.py` reads them as a declared sample

<!-- verified: 2026-12-26 -->

<!-- hosts: 99jobs.com -->
<!-- script: ninetyninejobs.py -->
<!-- countries: BR -->
<!-- terms-read: no-clause · https://99jobs.com/pages/terms · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:02:35Z, 222 B, md5 dc6ddd1adaed): comments only, no group. The home page (2026-12-26 03:35:31Z, 47 711 B, md5 28f63ff08e4d) was read once, only to take its «busca mais vagas» link (pilot, Q-b). `/opportunities/filtered_search` (2026-12-26 03:35:46Z, 129 348 B, md5 2fe81b95761e): `count_opportunities` 3 877, 25 cards, 20 distinct offers (a featured block repeats some), all at Brazilian places, all titles cut with «...»; «Ver Mais» loads the rest in the browser. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: the page's own count (3 877) printed beside the 20 offers read — a declared sample, not a match · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Brésil named it «à
construire». Offers live on employer sub-domains (`<company>.99jobs.com/vagas/<id>-<slug>`).

## What the script reads

The search page, once, at the address the home page links (its tracking query included, never
rebuilt). It is a **declared sample**: the 20 offers the page carries, against the stated total.
«Ver Mais» is a browser action, and the adapter composes no next page.

- **Each distinct offer becomes one record:** title (flagged `title_truncated` when the page
  cut it), company (`employer`), place, level, working mode, and the offer's address without
  its `utm_` query. The offer id is the ledger key.
- **`country`** is BR when the place ends in a Brazilian state code.
- An e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** a card whose address is not a 99jobs offer, or with no title. A
  page with no card is a misreading.

## Terms of use

*Read 2026-12-25 17:12:36Z* on `/pages/terms`. Among the uses forbidden to the user: «Copiar ou
duplicar o CONTEÚDO 99JOBS, no total ou em partes», and adapting or making available «o link
para qualquer CONTEÚDO 99JOBS … salvo se permitido por estes Termos». No clause names automated
access (searched: robô, automat-, spider, crawler, scrap-, mineração). The result is `no-clause`.
A user reads for their own search, and each record points to the offer on 99jobs; nothing is
republished.
