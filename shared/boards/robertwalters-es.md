# Board adapter — Robert Walters España (`www.robertwalters.es`, Spain): a recruitment firm — **716 stated, 716 adverts in the sitemap the rules declare, read in a real tab on 2026-12-18 with no challenge; `route: browser`, no script**. *Until then: the rules permitted us and the transport served a PerimeterX captcha (2026-10-05).*

<!-- verified: 2026-12-18 -->

<!-- hosts: www.robertwalters.es, robertwalters.es -->
<!-- script: none -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://www.robertwalters.es/quienes-somos/legal/aviso-legal.html · 2026-12-13 -->
<!-- host-forms-basis: `www.robertwalters.es` read, 27 837 B, md5 a11f1dfb5735, `certain: True`, **233 `Disallow` and ZERO `Allow`**, no `Crawl-delay`, one sitemap declared — and nothing in those 233 touches our path, so the guard permits `/` and `/sitemap.xml`, *which is exactly why what the transport does next matters* · 2026-10-05 -->
<!-- content: measured · **one real tab, 2026-12-18 07:29–07:30Z, no challenge on any page (Q40: a challenge served to our client does not close the tab). `/ofertas-de-empleo.html` states «716 resultados», 10 cards a page. Its pager is `?q=…&specialization=…&p=N&f=…`, and `robots.txt` refuses `*?*p=`, `*?*q=` and `*?*specialization=` to every agent: **no route turns the list**. `/sitemap.xml` (allowed) names `/advert_links.xml` and `/static_links_2.xml`; `/advert_links.xml` (allowed) holds **716 `<loc>`, 716 distinct, 716 distinct advert ids, all on www.robertwalters.es, all of shape `/<area>/jobs/<sector>/<id>-<slug>.html`**; `lastmod` 2026-10 (137), 2026-11 (334), 2026-12 (228) and 17 from 2025. One advert opened: no `JobPosting`; the page text carries «Tipo de contrato», «Especialización», «Sector», «Ubicación», «Salario». Over plain HTTP the same day `robots.txt` answered 200 and `/sitemap.xml` 403 (5 998 B)** · 2026-12-18 -->
<!-- content: measured · **the rules permit us by omission and the transport refuses — and the refusal is a CAPTCHA, so borne 2 stops here.** `/sitemap.xml` and the **ROOT** both answer **403 with 5 998 B**, and three fetches gave **three different md5s at identical length** (7cb90c5f27b5 / 61b8ecd5a4d8 / 961daad2ca82). *Locating the differing offsets — 84 bytes in 12 runs — shows a per-request **`Reference ID` UUID** repeated four times in the page, which is precisely why «fetch twice before comparing any fingerprint» exists: this body cannot be compared against another host's.* The page's title is **«Access to this page has been denied»**, its visible text is **«Please verify you are a human … because we believe you are using automation tools»**, and it contains **`captcha` 23 times and `PerimeterX` 5 times**, served from a Varnish/Fastly edge (`x-served-by: cache-fra-…`). **So this is an anti-robot control, borne 2 forbids answering it and forbids asking a candidate to, and the browser branch the 2026-09-07 decision would otherwise open is closed for the same reason.** *Second interstitial of the Spain pass after Milanuncios — that one was «Pardon Our Interruption» under HTTP 200, this one is PerimeterX under 403, so the vendor page and the status both differ and the borne does not.* **NOTHING IS DECLARED CLOSED** (§2 sexies: an anti-robot control is a limit of ROUTE, never a verdict on a board), and a refusal of this kind is DATED and expected to be replaceable — revolico and emploi-cm were each challenged on one day and served to a tab on another. Its 233 refusals are also worth one line for what they are: **100 of the 233 contain an unescaped SPACE** — four times Andalucía's eight and fifty times Euskadi's two — and their content is AEM (`/content/dam/robert-walters-redesign/country/<country>/files/…`) withdrawing **Australian job-description templates and Chilean «hot-candidates» PDFs from a SPANISH host**, which is a global file served per country rather than a Spanish policy. WHAT IS NOT ESTABLISHED: **this host produced no advert and no count by any route**, so nothing is known of its field shape, its size, or whether it publishes at all behind the control. METHOD: DNS resolved through two public resolvers for every host form before any conclusion; the guard taken on the host and on each exact path in turns distinct from the retrievals and exercised in BOTH directions; the refusal fetched TWICE on the same path before any fingerprint was compared, and the ROOT fetched separately because the verdict on a board is taken at the root and a refusal on a sitemap would only have had the scope of that sitemap · 2026-10-05 -->

<!-- witness: the list's own «716 resultados»; 716 distinct adverts in `advert_links.xml`, equal · 2026-12-18 -->
<!-- route: browser · 716 · 2026-12-18 -->

## What a session does, from a tab (2026-12-18, #1029)

1. Open `https://www.robertwalters.es/advert_links.xml` in a tab. It is the advert sitemap that `/sitemap.xml` names, and the rules allow it. If the tab shows a challenge, stop and click nothing.
2. Each `<loc>` is one advert, `/<area>/jobs/<sector>/<id>-<slug>.html`. **The number before the slug is the id to record.** `lastmod` is the date to sort on; 17 of 716 were from 2025 on 2026-12-18, so open those before trusting them.
3. Set the count against the «N resultados» of `/ofertas-de-empleo.html` (716 = 716 on 2026-12-18).
4. Open an advert for its fields. There is no `JobPosting`: «Tipo de contrato», «Especialización», «Sector», «Ubicación» and «Salario» are in the page text.
5. **Never the list's pager, nor its filters.** Every page after the first, and every filter, is a query (`p=`, `q=`, `specialization=`, `location=`…) that `robots.txt` refuses to everyone. The sitemap is the enumerator.
6. Over plain HTTP our client is refused (`/sitemap.xml` 403 on 2026-12-18), so this stays a tab: never a script.

## Split out of a grouped card on 2026-10-27 — #1205

This card and its two siblings — `hays-es.md` and `springprofessional-es.md` — were **one** card declaring **seven** host forms on a single `hosts:` line. The three firms were never in the same state, so no single card could tell the truth about all three: a verdict that fitted one was false of the others. **Nothing measured here changed in the split**; the dates, the figures and the method are those of 2026-10-05.

## Measured 2026-10-05

```
ROBERT WALTERS — les regles PERMETTENT, le transport sert un CAPTCHA

robots.txt         27 837 o  md5 a11f1dfb5735  read, certain TRUE
  groupe * UNIQUE  233 Disallow · ZERO Allow · aucun Crawl-delay
  aucune des 233 ne vise notre chemin -> la garde PERMET / et /sitemap.xml
  100 des 233 portent un ESPACE non echappe
    (4x les 8 de l'Andalousie, 50x les 2 d'Euskadi)
  leur contenu : AEM, /content/dam/robert-walters-redesign/country/<pays>/files/
    des modeles de fiche de poste AUSTRALIENS et des PDF « hot-candidates »
    CHILIENS — retires depuis un hote ESPAGNOL : un fichier GLOBAL servi par pays

le transport, et la RACINE autant que le sitemap
  /sitemap.xml   403   5 998 o   md5 7cb90c5f27b5
  /sitemap.xml   403   5 998 o   md5 61b8ecd5a4d8   <- DEUX lectures du MEME chemin
  /              403   5 998 o   md5 961daad2ca82   <- la RACINE aussi
  84 octets different en 12 intervalles : un « Reference ID » UUID PAR REQUETE,
  repete quatre fois dans la page
  -> empreinte MOUVANTE : ce corps ne se compare a aucun autre hote

ce que la page EST
  titre            « Access to this page has been denied »
  texte visible    « Please verify you are a human … we believe you are using
                     automation tools to browse the website »
  captcha x23 · PerimeterX x5 · servi depuis un bord Varnish/Fastly

  BORNE 2 : on ne repond jamais a un controle antirobot et on ne le demande
  jamais a un candidat — donc la voie navigateur que la decision du 07.09
  ouvrirait est fermee pour la MEME raison.
  Un refus de cette espece est DATE et attendu comme remplacable
  (revolico, emploi-cm). RIEN n'est declare ferme (§2 sexies).

  Deuxieme interstitiel de la passe : Milanuncios servait « Pardon Our
  Interruption » sous 200, celui-ci est PerimeterX sous 403 — la page du
  fournisseur et le statut diffèrent, la borne non.
```

## What this card does not say

**This host yielded nothing by any route**: its rules permit us, its root answers 403 behind a PerimeterX captcha, and borne 2 ends it there — for the browser as well as for the declared client. So nothing is known of its field shape, its size, or whether it publishes at all behind the control.

**And the refusal is a limit of ROUTE and not a verdict on the board.** A verdict of closure belongs to the owner (§2 sexies), and this card declares none.

## What the terms of use say

Read on 2026-12-13, in a tab (our client gets 403): the words for robots, bots, spiders, extraction, mining, copying, penalties and artificial intelligence (in Spanish too) were searched, then their paragraphs read.

«Aviso legal»: the site's contents belong to Robert Walters or its licensors, and «Cualquier acto de transmisión, distribución, cesión, reproducción, almacenamiento o comunicación pública total o parcial» needs its authorisation. No robot is named. **The reading applied:** a clause on copying that names no robot is read at its narrowest; one person reading adverts for their own job search distributes nothing.
