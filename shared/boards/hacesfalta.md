# Board adapter — Hacesfalta (`www.hacesfalta.org`, Spain): shipped as `hacesfalta.py` — paid posts in NGOs and the third sector: **561 emitted of the 561 the page's own data counts**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.hacesfalta.org -->
<!-- script: hacesfalta.py -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://www.hacesfalta.org/Contenido/default.aspx?idPagina=1520 · 2026-12-10 -->
<!-- content: measured · **`hacesfalta.py list`, 2026-12-10 13:54:42–14:16:35Z, exit 0: 94 pages read, 0 unread, 561 distinct adverts, 0 repeats, 0 cards misread, 0 advert pages unread; 561 emitted, 8 of them internships** · 2026-12-10 -->
<!-- witness: `"NumResultados":561` in the page's own data; for the reader the page shows the unfilled template «{{numResultados}} oportunidades» · 2026-12-10 -->

**What it is:** the job board of Fundación Hazloposible, for NGOs and the third sector. `empleate.md`
records it as a source of the Spanish national portal: the same adverts can be in both, never add them up.

**The rules:** `*` refuses the accounts, `/voluntario`, `/denuncia` and the answer forms
(`/oportunidades/*/interes*`). The list, its pages and the adverts are open. The adapter itself refuses
anything outside `/oportunidades/remuneradas/`: **volunteering (`/oportunidades/voluntariado/`) is never read.**

**The terms** («Aviso legal», `https://www.hacesfalta.org/Contenido/default.aspx?idPagina=1520`, read
2026-12-10 13:15:14Z; privacy policy, `?idPagina=1471`, 13:34:51Z): nothing on automated access, nothing on
copying, nothing on giving the content to an AI model.

**The route:** `/oportunidades/remuneradas/`, then `Default.aspx?pageIndex=N…`, 6 cards a page, newest
first. **The pager shows five pages and an arrow to the next five; its last window has no arrow**, so the walk
ends on the page after which no page is named. Each advert is then opened once, because a card has no
date. 2 s between requests: some 22 minutes.

**The record:** title, employer, place, category, level, kind of contract, duration and pay as the site
labels them, `posted`, `closes`. Five records were compared with their advert pages on 2026-12-10: title,
employer, place, country and closing day agree.

- **The employer comes from the card only.** 27 cards leave it blank; on such an advert the `JobPosting`
  names the board itself, «Fundación Hazloposible». It is not the employer, so `employer` is None and counted.
- **On its last day an advert is served without its `JobPosting`.** The closing day it shows is read
  instead, and `posted` is None (10 adverts).
- **`country`** is the one the card names. Beside Spain the runs met JO, CU and SN, 1 each. Where the
  site gives only «Ámbito Provincial», no town is named and that word is not emitted as a place.
- **Internships** (8) are emitted and flagged, on the site's level «Becario /prácticas», its contract «Prácticas», its
  category «Becas / Prácticas» or the title. A few sit under `/remuneradas/becasypracticas/`. 4 adverts carry
  the pay «No remunerada» inside this paid section: `salary` keeps the word, and the run line counts them.
- A good fifth of the offers are labelled «Orientada a personas con discapacidad» (121 of 562 in the page's data). That label is
  on the advert and is not carried.

**Not a route:** the declared sitemap, whose last dates were 2024-10-07 to 2025-01-07.

**Never emitted:** the advert's text and the organisation's profile. A telephone or an e-mail in a title or
an employer's name is withheld and declared; the run met none. A person's name can still come through in a title.
Some long titles are cut by the site itself.
