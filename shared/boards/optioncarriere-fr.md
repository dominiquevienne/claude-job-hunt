# Board adapter — Option Carrière France (`www.optioncarriere.com`): the aggregator's French instance — **`optioncarriere.py list --from`: the list pages the user's own browser saved, 20 jobs a page; 378396 stated on 2026-12-24** — on by default: no site terms after search (Q96) (#1107)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.optioncarriere.com, optioncarriere.com -->
<!-- script: optioncarriere.py -->
<!-- countries: FR -->
<!-- terms-read: none-found · https://www.optioncarriere.com/faqs · 2026-12-24 -->
<!-- content: measured · **the list page saved by the owner from their own browser, 2026-12-24 (459 795 B): `optioncarriere.py list --from` read 20 of its 20 cards, 20 distinct, the contract filled on 20/20 (salary on 17, «Postuler facilement» on 16); the page states 378396; page 1 read, no walk yet — «Page suivante» is a button, not a link** · 2026-12-24 -->
<!-- witness: the count in the page's own meta description («Consultez nos 378396 offres d'emploi en France»), against the cards read · 2026-12-24 -->
<!-- route: browser · 20 · 2026-12-24 -->

**The terms were not read**, 2026-12-10 at 18:52Z: The home page answers a browser check («check»), not the site. Read them before any script.

**Searched on 2026-12-24 — no site terms (`none-found`, Q96): on by default.** The pilot read them in a tab, about 12:0xZ, with no challenge shown and nothing clicked, following the site's own links only.
- **The footer of every page** has Candidats, Recruteurs, Partenaires, «A propos» (`/about-us`), «FAQ» (`/faqs`), «Confidentialité» (`/privacy-policy`) and «© 2026 Careerjet». **There is no site-wide terms link.** The operator is Careerjet.
- **`/privacy-policy`** covers data protection and cookies. It has no usage or automation clause.
- **`/faqs`** links «Conditions générales» only for the API.

Owner, 24.12 (Q96): «En l'absence de terms of use après recherche, l'adaptateur est mergé».

## API terms (do not bind this route) — read 2026-12-24

`https://www.optioncarriere.com/partners/api/terms-and-conditions` binds the **users of the free job-search API**, partners who embed it, not visitors of the site. This adapter does not use the API: it is a clause tied to another purpose (`shared/reading-terms.md`). It is quoted here as context. Among other things, it forbids:
- mass extraction «à des fins non liées à leur affichage aux chercheurs d'emploi et à la redirection de trafic vers Careerjet»;
- an independent database or a competing service, and redistribution as a data product;
- «Entraîner, affiner ou évaluer des modèles d'intelligence artificielle… à l'aide des données de Careerjet»;
- circumventing «les contrôles d'accès à l'API».

**Our use matches their spirit:** one job seeker, adverts shown to them, applications sent back to the source, no AI training, no redistribution.

## The route and the adapter (2026-12-24)

- **Our client is served a verification page** (HTTP 200, «Vérification requise», 2026-10-09 and 2026-12-08). It is never defeated. A tab of the user's own browser shows the list: the pilot's tab and the page the owner saved, 2026-12-24 (Q94).
- **`optioncarriere.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.optioncarriere.com/emploi`. If a check is shown, the user passes it; nothing is clicked for them.
  2. Save the page as «Web page, HTML only».
  3. Run **`optioncarriere.py list --from <file> […] [--read-at YYYY-MM-DDTHH:MMZ]`**.
- **The user reads one page unless they page on.** «Page suivante» is a button (`data-name="p" data-value="2"`), not a link, so no address is composed. Each page the user opens is saved and given to `--from`.
- **The record:**
  - read from `article.job` (`data-url="/jobad/<id>"`): id, the address (`https://www.optioncarriere.com/jobad/<id>`, exactly, or the card does not count, exit 6), the title, the employer, the place and its city;
  - the salary as printed («27 600-31 550 €/an»), and «Postuler facilement» as `easy_apply`;
  - the relative date: «Il y a N heures/jours» gives `posted_at` with its `posted_precision`.
- **Never emitted:** the description, and the save form and its tokens.
- **Tests:** `tests/fixtures/optioncarriere-list.html` is cut from the owner's page (md5 `26ec195b…`) to the meta description, eight cards and the pager button. It is scrubbed: every save form (`csrf_token`, `data-cjutd`), every description, every `<img>`; no script, style or search form. `test_the_fixture_carries_nothing_personal` holds it.

## Measured 2026-10-09 — a 200 that is not an answer

```
robots.txt        1 386 o   state read, certain True
  groupe *                  AUCUN Disallow · aucun Crawl-delay · aucun sitemap
/emploi          11 984 o   **HTTP 200**
  title                     « Optioncarriere »
  h1                        « Verification requise »    <- le SEUL discriminant
  contenu                   2 368 car. de texte : les keyframes d'un spinner
                            1 balise <a> · 0 JSON-LD · 0 lien d'annonce
```

**Pourquoi ce n'est pas écrit comme un refus de l'éditeur :** son fichier de règles n'interdit rien et ne nous nomme pas. Un contrôle antirobot servi en 200 est une infrastructure qui ne sait pas qui nous sommes — et la borne 2 interdit de le déjouer, par le navigateur comme par un script. **Donc : INDÉTERMINÉ, une seule requête, aucun réessai**, et la mesure se refait le jour où quelque chose a changé du côté de l'hôte.

**Ce qui reste à établir :** tout — le chemin de liste, ce qu'une annonce sert, et s'il existe une route que le défi ne garde pas.
