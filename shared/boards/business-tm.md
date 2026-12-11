# Board measurement — Business Turkmenistan — vacancies (`business.com.tm/ru/work/rabota/vakansii`, Turkmenistan): `business_tm.py` walks the «Вакансии» section pager — `path=rabota%2Fvakansii&page=N`, **not the `&p=N` this card and its issue both wrote** — and emits 1408 vacancies over 141 pages, reconciled against the host's own declared sitemap minus the 2 ids it carries that answer 404; the pager is taken rather than that sitemap because its `path=` bounds it to vacancies by construction where `/work/<id>` is flat and carries no category

<!-- verified: 2026-12-07 -->

<!-- hosts: business.com.tm -->
<!-- script: business_tm.py -->
<!-- route: http · 1408 · 2026-10-29 -->
<!-- countries: TM -->
<!-- terms-read: personal-use · https://business.com.tm/information/3/terms · 2026-12-10 -->
<!-- content: measured · **1 408 vacances émises sur les 141 pages du pageur de la rubrique « Вакансии », et le témoin FERME : le sitemap que l'hôte déclare en nomme 1 410, dont 2 répondent 404 et ne sont sur aucune page — 1 410 − 2 = 1 408.** Marche entière du 29.10.2026, 10 s par page. **LE PAGEUR EST GÉNÉRIQUE ET SA SECTION VIT DANS UN PARAMÈTRE DE REQUÊTE, DONC CE QU'IL ÉNUMÈRE EST CE QUE `path=` NOMME — ET CETTE FICHE COMME SON ISSUE ÉCRIVAIENT `&p=N`, QUE L'HÔTE NE SERT PAS.** Mesuré le 29.10.2026 03:21–03:29 UTC par le client déclaré, la garde prise sur chaque chemin exact dans un tour distinct, `bin/fetch-body.py`. Ce que l'hôte SERT : `path=rabota%2Fvakansii&page=N` à 9 occurrences, `path=rabota/vakansii` à 0 et `&p=` à 0 — la ligne `content:` du 17.09 portait le bon encodage et son H1 le mauvais, donc la fiche se contredisait elle-même. `/ru/work/rabota/vakansii` rend 200 et 43 266 o (`0ca8b6ed6105`) contre les 43 128 o et `f6c46cd30e8a` du 17.09 : le corps a dérivé. Le pageur déclare 141 pages, nommées par la page 2 ET par la page 141 ; 10 notices sur la page 1, la page 2 et la page 70 (la médiane), 8 sur la dernière. AUCUN `JobPosting`, AUCUN JSON-LD, AUCUN fil d'Ariane sur cet hôte : le plancher qui fait d'un enregistrement une vacance est POSITIF et DOUBLÉ — le `<title>` doit finir par `| Вакансии` ET le `categoryHeader` doit lire `Вакансии`, un désaccord entre les deux étant refusé. Éprouvé dans les DEUX sens : il retient les deux notices lues en entier et il REFUSE deux négatifs réels du même hôte, un `/advert/<id>` « Announcements » et un `/post/<id>` de presse, qui ne portent aucun lien `/ru/work/<id>`. **LA RUBRIQUE CV DE `naydizdes.md` NE SE REPRODUIT PAS ICI, ET C'EST MESURÉ DANS LES DEUX SENS** : `rezyume`, `rezume`, `resume`, `soiskatel`, `Резюме`, `резюме`, `Соискател`, `соискател` rendent chacun ZÉRO sur la page servie, et le parent `/ru/work/rabota` déclare la MÊME étendue — 141 pages — avec une page une identique id par id (5613..5622). Donc « Работа » == « Вакансии » aujourd'hui. Le refus du paramètre est quand même un plancher POSITIF, un whitelist d'UNE valeur et non une liste de refus, parce qu'un paginateur générique énumère ce qu'on lui donne et qu'une liste de refus parie qu'on a énuméré le problème. CONTACTS, et l'issue n'en nommait qu'un des trois endroits : l'annonceur est exposé en champ STRUCTURÉ (`place-info` libellé `Телефон:` / `Почта:`), puis dans le TEXTE de l'annonce, puis une TROISIÈME fois dans `<meta name="description">` et les balises `og:`. Aucun des trois n'est émis — les deux valeurs libellées sont abandonnées sans être décodées, le texte est expurgé, les métas ne sont jamais lues — et `withheld_fields` est DÉRIVÉ des libellés réellement servis : `Телефон:` est présent sur la notice 5622 et ABSENT sur la 4888, donc le champ VARIE sur le corpus. Le pied de page du site (`+993 61 89 14 98`, `info@business.com.tm`), identique sur toute page, n'est pas lu et ne compte jamais : déclarer avoir retenu ce que personne n'a déposé serait un mensonge sur notre propre discrétion, et il tirerait sur chaque enregistrement. AUCUN seuil de CHIFFRES n'est utilisé — les ancres sont `+993`, la forme d'une adresse et les LIBELLÉS. **ET C'EST LA MARCHE ENTIÈRE QUI LE JUSTIFIE, ce qu'aucun échantillon ne pouvait faire** : sur les 1 408 teasers il y a 86 suites de chiffres en FORME de téléphone — six chiffres, `NN-NN-NN`, `NNNN-NNNN` — et **ZÉRO des 86 n'est précédée d'un mot de contact dans les 80 caractères qui la précèdent** : toutes sont un âge (`18-25`), un horaire (`14:00-22:00`), un salaire (`2500-3000 манат`) ou un numéro d'annonce (`ASHGABAT-2026-037`). Un numéro d'Achgabat s'écrit sur SIX chiffres, donc un plancher à six les aurait TOUTES détruites — le défaut birman exactement. Et un teaser, l'id 4745, porte encore la chaîne `+993` après expurgation, ce qui est CORRECT : l'hôte a tronqué son propre teaser juste après `(+993)`, donc l'indicatif est seul sans aucun chiffre d'abonné derrière lui, et faire correspondre un indicatif nu substituerait « retenu » à ce que personne n'a déposé. L'expurgation du teaser TIRE sur 4 des 1 408 (trois un téléphone, une une adresse) : une lecture antérieure de cette mesure, prise sur 38 items, disait 0 et appelait la branche morte. La date est ABSOLUE, contrairement à `naydizdes.md` : l'hôte imprime `DD.MM.YYYY` dans la liste, donc `posted` est une vraie date — les 1 408 en portent une, du 29.10.2025 au 28.10.2026. Les lieux servis : Ашгабат 1 095, Балкан 148, Ахал 68, Лебап 36, Мары 12, Дашогуз 7, et 42 sans lieu. La liste porte AUSSI le lieu et l'employeur, chacun nommé par son icône (`fa-map-marker`, `fa-building`), 37 des 38 items portant les deux — donc `--details` n'achète que le texte INTÉGRAL. `robots.txt` fait 209 o, groupe `*`, sept refus dont AUCUN ne vise `/ru/work/`, et **aucun `Crawl-delay`** : ce n'est pas une absence de limite de débit, donc la cadence est la NÔTRE — 10 s, celle exercée à la mesure sans incident. · 2026-10-29 -->
<!-- content: measured · **`/ru/work/rabota/vakansii` (200, 43 128 B, md5 f6c46cd30e8a identical on two reads) lists ten notices `/ru/work/<id>` («Помощник генерального директора», 17.09.2026, «Описание вакансии …») with a pager `/ru/work/a/index?path=rabota%2Fvakansii&p=N`; no count stated, no JobPosting; `_robots.allowed` → open, certain; the pager's end and the notice not read** · 2026-09-17 -->
<!-- witness: le sitemap que l'hôte DÉCLARE nomme 1410 chemins `/work/<id>`, ids 4115..5622, 98 trous dans l'étendue brute ; 2 de ces ids — 4115 et 4116 — sont sur AUCUNE page du pageur et répondent HTTP 404, et 1410 − 2 = 1408 = ce que la marche entière a ÉMIS. **Deux énumérateurs déclarés par l'hôte qui concordent, et ce n'est pas notre propre extraction.** La taille de page a été mesurée sur TROIS pages avant que la marche entière ne la confirme sur les 141 : un total qui ferme sur une taille SUPPOSÉE est le `51 + 345 = 396` de #671, qui était une coïncidence et non une décomposition. Et un compte de `<loc>` nomme une TAILLE, jamais une NATURE — c'est précisément pourquoi l'énumérateur retenu est le pageur. · 2026-10-29 -->
<!-- witness: none — the page states no count · 2026-09-17 -->

**Found by the Turkmenistan search of #604 (a country never searched),
measured 2026-09-17 16:25–16:27 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written
on #604: a Russian search («вакансии Ашхабад сайт работа Туркменистан …»)
naming the national portals and classifieds; no composed host names; no
public employment service found online. *A measurement, not an adapter.*

```
_robots.allowed('business.com.tm', '/ru/work/rabota/vakansii')   open, certain
GET https://business.com.tm/ru/work/rabota/vakansii               200 ×2, identical — ten /ru/work/<id> notices, a pager
```

## 2026-12-07 — la marche entière ne se tait plus (#1545)

Lancée par défaut, `list` parcourt les 141 pages du pageur à 10 s d'intervalle,
soit environ 24 minutes, et **n'imprimait rien avant la fin** : pour un appelant,
c'est un blocage. Après la page une, elle annonce maintenant pages, requêtes et
minutes, notices de `--details` comprises, puis écrit une ligne de progression au
moins toutes les 45 s.

**Les 10 s restent, et elles sont MESURÉES** : c'est la cadence de la marche
entière du 29.10, faite sans incident. Aucune cadence plus courte n'a jamais été
exercée ici, alors qu'un hôte silencieux a levé un antirobot ailleurs dans ce
dépôt après neuf requêtes.

```
2026-12-07 10:50–11:14Z  list (défaut) · 141 pages · 1 410 émises, 1 410 clés distinctes
                         title, url, ledger_id, posted 1 410/1 410 · 28 lignes de progression
```
