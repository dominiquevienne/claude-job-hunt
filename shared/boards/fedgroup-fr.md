# Board adapter — Fed Group (`www.fed-group.fr`, France): the group's recruitment brands (Fed Finance, Engineering, Supply, Construction, Medical…) — shipped as `fedgroup.py`, **1 220 of the 1 220 «résultats» its own list states on 2026-12-09**; the host the country page named (`www.fedgroup.fr`) does not exist

<!-- verified: 2026-12-09 -->

<!-- hosts: www.fed-group.fr -->
<!-- script: fedgroup.py -->
<!-- countries: FR -->
<!-- terms-read: personal-use · https://www.fed-group.fr/conditions-generales-utilisateur · 2026-12-10 -->
<!-- content: measured · **`fedgroup.py jobs` read 1 220 distinct offers of the 1 220 `/offres` states, 102 pages of 12, 2026-12-09 13:01:35–13:05:00Z, exit 0.** The rules (`User-agent: *`) refuse `/admin` and every filter and sort parameter (`brand=`, `query=`, `location=`, `order=`, `sort=`…, and `page=1` at the end), no `Crawl-delay`: the walk sends none of them. 425 of the 1 220 advert paths carry no `-jo-<id>` number and are keyed by their slug. · 2026-12-09 -->
<!-- witness: robots-verdict · state read · certain True · https://www.fed-group.fr/robots.txt · 200, 415 B · 2026-12-09 — fetched 12:52:35Z under the declared identity; `_robots.allowed("www.fed-group.fr", "/offres", agents=("claude-user",))` True. -->
<!-- witness: the list's own «1220 résultats» (2026-12-09), printed beside the count emitted · 2026-12-09 -->

## Shipped 2026-12-09 (#1113): the group's own host, found by a source and read

**The host named on the France page is not the group's.** `www.fedgroup.fr` is NXDOMAIN and
`fedgroup.fr` is a registrar's parking page (sections below). **The group's site is
`www.fed-group.fr`.** A web search on 2026-12-09 named it («Toutes les offres Fed», `/offres`,
and per-brand pages such as `/fed-business/offres`), and the host was then read: rules,
sitemap index, list and adverts, all served under the declared identity.

| 2026-12-09, live | |
|---|--:|
| stated by `/offres` | 1 220 |
| pages of 12 read (`/offres`, then `?page=2…102`) | 102 |
| distinct offers emitted | 1 220 |
| keyed by slug (no `-jo-<id>`) | 425 |
| brands (top) | fed-finance 422, fed-engineering 200, fed-supply 153, fed-construction 120, fed-medical 111 |
| `sitemap_offres.xml` `<loc>` | 1 227 (not used: the list states its own total) |

**A first run read only 795 of 1 220**, because it required `-jo-<id>` in the path. A per-page
count showed 12 anchors on every page and nothing repeated, so the reader was at fault, not
the list. It now accepts every `/<brand>/offres/<slug>`.

**Each card gives:** the title, the brand, the contract (CDI 639 of the first 795 read, then
Intérim and CDD), the place, the date the card shows, and the salary band. **The card's excerpt
is never emitted: it names the recruiter in prose** («Je m'appelle …»). `ad <url>` reads the
advert's `JobPosting` (`datePosted`, `validThrough` — 30 days on the advert read —
`employmentType`, place, salary), never its `description`.

## Measured 2026-10-17 — the live host was retrieved: a parked name, and a `state` that was the scheme's

**The robots verdict this card carried as its witness until 2026-12-09, about the parked `fedgroup.fr` (moved here word for word when `www.fed-group.fr` took the witness position):** robots-verdict · state unrecognised · certain False · http://fedgroup.fr/robots.txt · 200, 1 B · 2026-10-27 — **CALLED, never re-read**: `_robots.allowed("fedgroup.fr", "/", agents=("claude-user",))` at 03:44:31Z, the first time the REPAIRED module has been asked about this host. Only `/robots.txt` was read, which IS the guard; no page of any host was retrieved. Two facts, and the `content:` line of 2026-10-17 above predicted only the first. **The scheme repair of #1142 is LIVE**: the record carries `scheme: http` and `schemes_tried: ["https", "http"]`, so the fallback fires on a TRANSPORT failure and the verdict reports the scheme that ANSWERED — points 1 and 2 of that issue are verified ON THE OBJECT here, where they had been reported and not checked. **And `state: read · certain: True`, which the line above asserts, is NOT what the instrument renders.** A one-byte body — a bare newline — carries no `User-agent`, `Disallow` or `Allow` line, so `_looks_like_rules()` is false, the state is `unrecognised`, and #128 holds that at `certain: False` on purpose: a body nobody could recognise establishes nothing. `allowed: True` either way and NO conduct changes; what the card got wrong is that it claimed an open door by KNOWLEDGE where the module still renders one by IGNORANCE — the very pair whose only separator is `state`. **That claim was a PREDICTION about our own instrument's output, written while the scheme was still hard-coded three times over, and reading it today as a measurement is exactly what this field exists to stop.** RESIDUE, measured and NOT repaired in this pass: whether an EMPTY rules file served at 200 should be an established absence — the owner's table of 13.09 (#283) reads «200 lu → ses règles, certain: True» — is a question about `_looks_like_rules()` and not about decision «A», and its direction is to DOUBT, so nothing is opened by leaving it.

```
https://fedgroup.fr/          Connection refused (errno 61)   pas d'ecouteur TLS
http://fedgroup.fr/           HTTP 200 · 2326 o · nginx        page de PARKING Gandi
                              md5 eb1335a03f0e624572576e90cfb7b57b
http://fedgroup.fr/robots.txt HTTP 200 · 1 o (un saut de ligne) state read · certain TRUE
                              md5 68b329da9893e34099c7d8ad5cb9c940
garde sur l'hote EXACT, jeton `claude-user` seul, dans un tour DISTINCT :
  allowed true · kind no-rules-connection · state no-rules · certain false
  -- et ce verdict est celui du SCHEMA : `_robots.py:329` ne construit que https
```

**CORRECTION DATÉE.** This card recorded, on 2026-10-09: «0 bytes of rules on the live host, `state: no-rules`, `certain: False` ... an open door by IGNORANCE and not by knowledge», and «**NO CONTENT HAS BEEN RETRIEVED FROM THE LIVE HOST**». Both are now measured, and both move: the live host **does** serve content, and its rules **are** read. The old reading was true of **HTTPS** and was written as a fact about the **HOST** — the same family as a verdict taken on `/` that is read as a verdict on the ad pages, and as a refusal read on the wrong host, with the varying thing being the **SCHEME** this time.

**WHAT VARYING ONE THING BOUGHT.** The first retrieval of this turn refused at the transport, and stopping there would have published «the live host serves nothing» — which is exactly the failure this card had warned about, a page that would read as a dead board. Only the port changed between the two requests.

**WHAT THE PARKING PAGE DOES AND DOES NOT SETTLE.** It settles that `fedgroup.fr` serves no board: the registrar says the name is parked, in its own words. It settles nothing about Fed Group as a company, and **no candidate host is proposed here, because none was measured** — guessing a sibling domain is the devinette that cannot be verified by the thing it invents.

**WHAT REMAINS, AND WHO HOLDS IT.** (a) The FRA country page still names the dead form `www.fedgroup.fr`; the published pages are the artefact session's by the ceiling of §2 bis's third source, so this card names the fact and does not touch the page. (b) The instrument defect above is this repository's code, not a host's behaviour, and it is reported as MEASURED — the URL-building line was read and the two ports were retrieved.

## Measured 2026-10-09 — the page names a host that does not exist

```
www.fedgroup.fr   @1.1.1.1   NXDOMAIN        <- la forme que la page FRA nomme
www.fedgroup.fr   @8.8.8.8   NXDOMAIN           deux resolveurs, jamais deux hotes
fedgroup.fr       @1.1.1.1   NOERROR  217.70.184.38
fedgroup.fr       @8.8.8.8   NOERROR  217.70.184.38
fedgroup.fr/robots.txt       0 o · state no-rules · certain FALSE
                             -> porte ouverte par IGNORANCE, pas par connaissance
                             (contre roberthalf.fr : 404, state absent, certain TRUE)
```

**Ce qui restait à établir est ÉTABLI le 17.10.2026 — voir la section de ce jour :** l'hôte vivant sert une page de PARKING de registrar sur le port 80 et refuse la connexion sur 443, et son fichier de règles se LIT (200, un octet) sur le port qui répond — donc le `no-rules` du 09.10 était le verdict du SCHÉMA. *Et la page pays porte toujours la forme morte : c'est elle qu'il faut corriger le jour où cette fiche devient un adaptateur, sinon le script ne se connectera jamais et l'échec ressemblera à un board mort — elle est à la session des artefacts.*
