# Board adapter — EmpleoNuevo (`m.empleonuevo.com`, Mexico, #2924): a regional job board (Baja California) whose list page ships its newest 20 vacancies in its Nuxt state; `empleonuevo.py` reads them as a declared sample

<!-- verified: 2026-12-26 -->

<!-- hosts: m.empleonuevo.com -->
<!-- script: empleonuevo.py -->
<!-- countries: MX -->
<!-- terms-read: no-clause · https://m.empleonuevo.com/terminos-y-condiciones · 2026-12-25 -->
<!-- content: measured · `robots.txt` of `empleonuevo.com` (2026-12-25 17:11:50Z, 316 B, md5 01a7155f0bc9, served from `www.`) and of `m.empleonuevo.com` (read by the guard 2026-12-26): `*` refuses only `/confidenciales/*`, which a named list of search crawlers (Googlebot, Bingbot, OAI-SearchBot, ChatGPT-User, …) may read; `/empleos` permitted with `certain: True`, no `Crawl-delay`. `/empleos` (2026-12-26 01:56:04Z, 1 348 980 B, md5 dac5e86e752f): «2275 empleos disponibles», `window.__NUXT__` with 20 publications (`skipAmount: 20`), all 20 linked on the page, none flagged `hide_vacancies_from_bots`, none confidential, all in Baja California; no second page linked. The only page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: none — the page's own counter (2275) read once; a run reads 20 of it and says so · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Mexico named it «à
construire», with no card and no issue. Published by Morzan Corporation S.A. de C.V.; the
vacancies measured were all in Baja California (Tijuana, Mexicali, Ensenada).

## What the script reads

`/empleos`, once. **A declared sample:** the page renders the 20 newest vacancies, and the rest
load as the reader scrolls, from the site's API (`/api/v1/`), which this adapter does not call.

- **The state** is `window.__NUXT__=(function(a,b,…){return {…}}(…))`: an object literal whose
  repeated values are the function's arguments. The adapter maps each argument to its name and
  resolves every field it reads; a field that names no argument makes the run partial.
- **Each publication becomes one record:** the title, `posted` from `publication_date`, the
  place (`city_job`, `state_job`), the contract, and the company (`fiscal_name`), unless the
  vacancy is `is_confidential`, when `employer` is null.
- **`hide_vacancies_from_bots`** is the site's own flag on every publication: one that sets it is
  never emitted, and the summary counts it.
- **`url`** is the page's own link `/empleo/<state>/<city>/<slug>/<publication_id>`.
- The requirements and descriptions carry addresses and e-mail addresses to send a CV to; they
  are never carried. An e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** a publication with no title, no link on the page, or a value not
  resolved. A page with no state or no publication is a misreading.

## Terms of use

*Read 2026-12-25 17:13:54Z* on `/terminos-y-condiciones`: the user undertakes not to use the
portal «con fines o efectos ilícitos, lesivos de los derechos e intereses de terceros … o de
cualquier forma puedan dañar el portal o impedir la normal utilización»; the rest is the privacy
policy and the companies' licence. No clause names automated access or copying. The result is
`no-clause`: a user reads for their own search, and every record names its source.
