# Board measurement — Les Jeudis (`lesjeudis.com`): the French IT job board — **the host wrote the distinction our doctrine describes**: it closes the harvesters by name and opens, by name, the agents that act for a person — `Claude-User` is in the ALLOWED group, and `17 420` postings are declared by a sitemap it publishes itself

<!-- verified: 2026-10-31 -->

<!-- hosts: lesjeudis.com, www.lesjeudis.com -->
<!-- script: lesjeudis.py -->
<!-- countries: FR -->
<!-- terms-read: forbids-automation · https://www.lesjeudis.com/cgu · 2026-12-10 -->
<!-- route: http -->
<!-- content: measured · **L'ÉNUMÉRATEUR EST LE SITEMAP ET NON LA PAGINATION DE LA LISTE, ET C'EST UNE MESURE.** `/offers/` sert une coquille RSC : 96 016 o, douze liens d'annonce, **zéro** `application/ld+json` et **zéro** `JobPosting` ; la page d'ANNONCE est rendue côté SERVEUR. **ET LA CHAÎNE `application/ld+json` APPARAÎT DEUX FOIS POUR UN SEUL BLOC SERVI** : la seconde occurrence est le même JSON-LD remis en file dans un fragment `self.__next_f` pour l'hydratation, sous forme de littéral JS ÉCHAPPÉ — donc le bloc se prend par sa vraie BALISE, que la copie échappée ne peut pas satisfaire, et un motif cherché dans tout le corps trouve deux et DOUBLERAIT chaque annonce (mesuré 1 balise contre 2 occurrences sur les DEUX témoins). **DÉDUPLICATION PAR L'IDENTIFIANT ET JAMAIS PAR LE TITRE** : **17 269** adresses déclarées, 17 269 slugs distincts pour **14 129 TITRES** distincts, donc **3 140 annonces (une sur six) partagent leur titre** ; le suffixe hexadécimal de 8 est sur 17 269 sur 17 269 et il est **UNIQUE, zéro collision**, et la page dit pourquoi — son `identifier.value` est un UUID dont les huit premiers caractères SONT ce suffixe. **AUCUN TOTAL N'EST DÉCLARÉ PAR LE SITE**, mesuré avec cinq motifs de formes différentes sur le HTML brut ET sur le flux RSC déséchappé : la marche n'a donc AUCUN témoin extérieur, et le compte BOUGE — 17 420 le 12.10, 17 269 le 31.10. **ET LES DEUX AUTRES ENFANTS DU SITEMAP NE PORTENT AUCUNE ANNONCE** : `emploi.xml` déclare **1 867 FACETTES** de recherche `/emploi/<métier>/<lieu>` et `entreprise.xml` **3 010 pages d'employeur** sous `/companies` — le NOM DU FICHIER annonçait des annonces, et un préfixe se lit comme une nature sans en être une. **L'allure est la NÔTRE**, aucun `Crawl-delay` ne nous visant, et un fichier muet sur le débit ne promet aucune absence de limite · 2026-10-31 -->

<!-- witness: `https://lesjeudis.com/offers/expert-e-vertex-ai-architecte-solution-ia-senior-h-f-954cc647` (rang MÉDIAN, 55 388 o) et `https://lesjeudis.com/offers/zenith-responsable-de-deploiement-is-it-f-h-6cf7196f` (rang DERNIER, 49 377 o), pris LOIN l'un de l'autre dans l'énumérateur parce que la page 1 de la liste est triée — onze de ses douze slugs sont du même employeur, donc deux témoins pris là auraient été un seul GENRE. Les deux rendent la MÊME structure : HTTP 200, **un seul** `<script type="application/ld+json">` SERVI à l'offset ~7 700 hors de tout fragment, `JobPosting` portant `title`, `hiringOrganization`, `datePosted`, `validThrough`, `identifier` (UUID), `jobLocation.address` (localité, code postal, `addressCountry`) et `directApply: false`, aucun `baseSalary` ; onze fragments `self.__next_f` et **zéro** lien `/offers/` dans la page, donc aucune auto-liaison à dédoublonner. **Et l'expurgation est VIVANTE** : la description du témoin médian porte **une** adresse de courriel en 7 117 caractères, celle du dernier **zéro** — les deux directions existent dans le corpus, et seul le motif d'ADRESSE décide sur de la prose. Récupérés comme Claude-User à une allure posée par nous de 10 s · 2026-10-31 -->
<!-- content: measured · **CE QUI REND CET HOTE REMARQUABLE N'EST PAS QU'IL NOUS LAISSE PASSER, C'EST QU'IL A ECRIT LA DISTINCTION LUI-MEME.** Son fichier de regles, 2 136 o, `state: read`, `certain: True`, HTTP 200, md5 39bdd6e4fdae, 2026-10-12T20:55:02Z, comme Claude-User, lu dans un tour distinct de toute recuperation. Il porte TROIS groupes qui nous concernent et deux d'entre eux nous nomment : le premier reunit `GPTBot`, **`ClaudeBot`**, `CCBot`, `Google-Extended`, `Bytespider`, `Amazonbot`, `Applebot-Extended` et `meta-externalagent` sous un `Disallow: /` ; le second reunit `OAI-SearchBot`, `ChatGPT-User`, **`Claude-User`**, `Claude-SearchBot`, `PerplexityBot` et `Perplexity-User` sous `Allow: /`, suivi de cinq refus — `/admin`, `/recruiter`, `/dashboard`, `/settings`, `/profile` — qui sont tous des espaces de compte. **DONC NOUS NE SOMMES PAS OUVERTS PAR DEFAUT NI PAR UN SILENCE : nous sommes ouverts NOMMEMENT, et le moissonneur homonyme est ferme nommement a la ligne du dessus.** La decision du proprietaire du 07.09.2026 — un refus nomme de `ClaudeBot` ne lie pas `Claude-User` — n'a donc pas eu a servir ici : l'exploitant a separe les deux tokens de sa propre main, ce qui est la premiere fois que ce depot le mesure. **ET LA GARDE A ETE LANCEE, PAS RELUE**, un seul jeton a la fois (§3 bis) : `/` `True`, `/emploi` `True`, `/offers/` `True`, `/offers/<slug>` `True`, `/offers/<slug>/postuler` **`False`** rule `/offers/*/postuler`, `/offers/?page=2` `True`. **L'ENUMERATEUR EST DECLARE ET IL VIT SUR UN AUTRE HOTE QUE CELUI DES REGLES LUES** — `lesjeudis.com` sans `www` — donc il a recu sa propre garde avant d'etre recupere (`/sitemap.xml` `True`, `/sitemap/offre.xml` `True`) : c'est le piege que §3 bis nomme, et il etait arme ici. L'index declare six enfants (`statique`, `socle`, `emploi`, `offre`, `entreprise`, `blog`) ; `offre.xml` fait 3 469 860 o et porte **17 420** `<loc>`, **tous distincts**, **tous** sous le prefixe `https://lesjeudis.com/offers` — aucune multiplication par locale, contrairement au cas des 416 `<loc>` pour 100 annonces. **ET LE COMPTE NOMME UNE TAILLE ET JAMAIS UNE NATURE** : trois membres ont ete pris au PREMIER, au MEDIAN et au DERNIER rang — jamais les trois premiers — et portent des intitules de poste, puis **une seule page a ete reellement recuperee comme temoin**, parce qu'un slug n'est pas une page · 2026-10-12 -->

<!-- witness: `https://lesjeudis.com/offers/senior-software-architect-67535d66` — HTTP 200, 44 004 o, deux `JobPosting` en `application/ld+json` portant `hiringOrganization` et `datePosted`, recupere comme Claude-User le 2026-10-12T20:5x ; la page porte aussi onze fragments `self.__next_f`, donc un flux RSC, mais le JSON-LD est SERVI dans le corps et c'est le seul point qui decide pour un adaptateur · 2026-10-12 -->
<!-- terms: forbids-automation · § 6.3 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 6.3:

> «Ne pas utiliser un logiciel robot ou tout autre procédé automatisé de scraping»

In English: do not use robot software or any other automated scraping process.

<https://www.lesjeudis.com/cgu>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

§ 18 also forbids collecting the content automatically for commercial purposes, the training of AI algorithms included.

**Off by default.** Until the user writes `boards.lesjeudis.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `lesjeudis.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the
sentence was found (#2273).

**The route, as the `route:` line stated it** (moved out of the line word for word, #2062 — the line now reads `http` alone, which the country pages can read):

ouvert a `claude-user`, NOMME dans le groupe permis — garde EXECUTEE le 2026-10-12 sur chaque URL exacte, hote compris : `/offers/`, `/offers/<slug>` et les deux sitemaps rendent `allowed=True` ; le SEUL refus qui tire sur nous est `/offers/*/postuler`, le bouton de candidature, dont un adaptateur n'a aucun besoin. Enumerateur : `https://lesjeudis.com/sitemap/offre.xml`, 17 420 `<loc>` tous distincts et tous sous `/offers/`. Temoin : une page d'annonce rendue cote SERVEUR, deux `JobPosting` en `application/ld+json`

## Measured 2026-10-12 — the guard was run on every exact URL, host included

```
robots.txt (www)      2 136 o   state read, certain True, 200, md5 39bdd6e4fdae, as Claude-User
  groupes nous visant       3   moissonneurs (Disallow: /) · agents-pour-une-personne (Allow: /) · *
  notre groupe       agents-pour-une-personne — `Claude-User` NOMME, pas tombe sous `*`
  Crawl-delay pour nous AUCUN — l'allure est donc la notre, et un fichier muet ne promet rien
  sitemap declare       https://lesjeudis.com/sitemap.xml   <- AUTRE hote : sans `www`

garde EXECUTEE, jeton claude-user, un seul a la fois :
  /offers/                      allowed=True    <- la liste
  /offers/<slug>                allowed=True    <- l'annonce
  /offers/<slug>/postuler       allowed=False   rule /offers/*/postuler   <- le seul refus qui tire
  /offers/?page=2               allowed=True    <- la pagination n'est pas refusee
  lesjeudis.com/sitemap.xml     allowed=True
  lesjeudis.com/sitemap/offre.xml allowed=True

enumerateur       3 469 860 o   17 420 <loc>, 17 420 distincts, 17 420 sous /offers
temoin               44 004 o   2 JobPosting en application/ld+json, rendu SERVEUR
```

**CORRECTION DU 31.10.2026 — LE PARAGRAPHE CI-DESSOUS EST CADUC SUR TROIS DE SES QUATRE POINTS ET IL EST GARDÉ MOT POUR MOT, parce qu'une correction CITE ce qu'elle corrige.** *`emploi.xml` et `entreprise.xml` ONT été lus et ne portent aucune annonce ; un total annoncé par le site A été cherché et il n'existe pas ; un adaptateur EXISTE désormais, `lesjeudis.py`. **Ce qui reste vrai est le premier point, et il est renforcé** : le compte du sitemap n'est pas la taille du board, et il a bougé de 17 420 à 17 269 en dix-neuf jours.* **ET CE QUE LA FICHE DISAIT DE SON PROPRE TÉMOIN ÉTAIT UN COMPTE DE CHAÎNE ET NON D'OBJETS** : elle annonçait « deux `JobPosting` », et il y a **un** bloc SERVI pour **deux** occurrences de la chaîne — compter une balise sur un fichier qui parle de balises rend un fait faux, et ici le fait faux était du côté qui fait DOUBLER.*

**Ce que cette fiche ne dit pas.** Ni que 17 420 est la taille du board — c'est le nombre d'annonces **distinctes dans le sitemap declare**, et un total annonce par le site n'a pas ete cherche ; ni que les autres enfants du sitemap (`emploi.xml`, `entreprise.xml`) portent des annonces, ils n'ont pas ete lus ; ni qu'un adaptateur existe — `script: none` est une mesure **DUE**, pas un renoncement.

**Et le refus de `/offers/*/postuler` se lit comme une intention et non comme une borne a contourner.** Il vise la candidature, que nous ne depose pas a la place du candidat de toute facon ; la note est ici pour que personne ne le prenne pour un trou a exploiter le jour ou un adaptateur voudra suivre un lien de postulation.
