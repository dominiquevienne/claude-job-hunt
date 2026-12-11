# Board adapter — Emprego Xunta (`emprego.xunta.gal`, Spain/Galicia): the Galician public employment service — shipped as `empregoxunta.py`; ONE post of the page's own Drupal form returns every offer of the four provinces, and the recruiter's contact medium leaves every record, declared by its kind

<!-- verified: 2026-12-07 -->

<!-- hosts: emprego.xunta.gal -->
<!-- script: empregoxunta.py -->
<!-- host-forms: emprego.xunta.gal -->
<!-- countries: ES -->
<!-- terms-read: no-clause · https://emprego.xunta.gal/gl/aviso-legal · 2026-12-11 -->
<!-- host-forms-basis: read — `emprego.xunta.gal` serves rules (`state: read`, `certain: True`, 2 027 B, md5 96ef753f2731) and they are DRUPAL'S STOCK FILE unmodified; `emprego.xunta.es` is a DIFFERENT address (85.91.64.81 against 85.91.64.105) and serves NONE (`state: no-rules`, `certain: False`); `www.emprego.xunta.gal` does not resolve on either 1.1.1.1 or 8.8.8.8; `xunta.gal` serves its own 433 B of rules with 16 `Disallow` — four forms, four different answers, and the one that matters is the first · 2026-10-05 -->
<!-- content: measured · 286 offers read by `empregoxunta.py jobs` on 2026-12-07 in ONE post of the page's own form (GET 200, POST 200, 739 269 B of Drupal commands), 286 distinct identifiers, every row with its detail; 286 records with a contact withheld — 242 a telephone medium, 31 an e-mail medium, 13 an address or number inside «Detalles»; dates printed 2026-10-21 → 2026-12-07; 297 offers on 2026-10-05 · 2026-12-07 -->

<!-- witness: none — the board states no total anywhere and no offer states it is open; 286 is OUR count of distinct identifiers in the one table it returns · 2026-12-07 -->

## Shipped 2026-12-07 — `empregoxunta.py`, one post and two rows per offer

**What it does.** GET the form's own `https://` address (never the root, which degrades itself to a 400 — see below), read `form_build_id`, and POST `selector_provincia=1` («Ver todas»), `selector_orden=4` («Data») to `?ajax_form=1`, with the GET's cookies. The largest `insert` among the AJAX commands is the table; each offer is a `tr.tr-parent` (identifier, trade, locality, date) and a `tr.tr-son` of the same `data-id` carrying a `<dl>`.

**What it emits.** `id` and `ledger_id` (the board's identifier, `dd/dddd/ddddd`, or `EXT/…` for 3 offers relayed from outside), `title` (the trade), `location` (the locality as the board writes it), `dated` (the «Data» column — a date the board prints, not a status), `details` (scrubbed), `apply_url` and `apply_behind_login`.

**No offer has a public page.** The only per-offer link, «SOLICITAR», opens the candidate login — 286 of 286. `url` is the search page with the identifier as its fragment, so a ledger line still names the offer it records.

**Contacts.** «Medio de Contacto» never leaves the board: its KIND goes to `withheld_fields` (`contact_phone` 242, `contact_email` 31, absent on the 3 relayed offers). The 012 helpline printed under every offer is the Xunta's own and is not carried. «Detalles» goes through the e-mail and telephone scrub; *a span of dates joined by a dash without spaces (`01/01/2027-31/03/2027`) is not a number, and the bench holds it.* Residual after the run, measured on the output: 0 `@`, 0 nine-digit run.

**Live run 2026-12-07:** 286 rows, 286 identifiers, 286 emitted, 0 rows without their detail, exit 0.

## Measured 2026-10-05 — 297 offers in one request, and every one of them carries a contact

```
robots.txt            2 027 o   groupe *, 34 Disallow / 18 Allow
                                = LE FICHIER PAR DEFAUT DE DRUPAL, non modifie
                                aucun agent d'IA nomme, aucun Crawl-delay -> 2 s a nous
                                DECLARE AUCUN SITEMAP
/sitemap.xml        124 029 o   286 <loc>, 286 lastmod (2024: 3 · 2025: 170 · 2026: 113)
                                les 286 sur speg15.xunta.gal, QUI NE RESOUT PAS
                                aucune des 286 n'est une annonce
https://.../          301   ->  http://.../gl        <- le site DEGRADE son schema
http://.../gl         301   ->  http://.../gl/
http://.../gl/        400       « The provided host name is not valid for this server. »
https://.../gl        200       (en direct, sans suivre : sain)
POST .../?ajax_form=1 200       777 851 o de commandes Drupal
  commande insert           478 961 o de table, 597 <tr>, 233 314 car. de texte
  offres par IDENTIFIANT    297 distincts (colonne) ∩ 297 (detail) = 297, 0 de chaque cote
  « Medio de Contacto »     297 / 297
  « Teléfono » etiquete     206 / 297
  regle a 9 chiffres        547 appariements, DONT 297 = la helpline 012 du board
```

**Found by the Spain pass of #949.** The country page carried this host as «&nbsp;à construire&nbsp;»
with «&nbsp;Service public de l'emploi de Galice… Site public, joignable.&nbsp;» *Joignable is true,
and it is true in a way the root cannot show.*

### The root answers 400 while the site is healthy — and the cause is the site's own redirect

**`https://emprego.xunta.gal/` redirects to `http://emprego.xunta.gal/gl`** — the scheme is
*downgraded by the site itself* — **and over plain HTTP the application refuses its own hostname**
with Drupal's trusted-host message. *Fetched directly, `https://…/gl` answers 200.*

> **A client that follows redirects faithfully — which is the correct behaviour — ends on a 400,
> and a 400 on the root reads exactly like «&nbsp;the board is down&nbsp;».** *Nothing in the response
> says a redirect was involved: the status is real, the body is real, and the diagnosis is wrong.*

*This cost two false diagnoses before the chain was read.* **First I read the 400 as the
application refusing the hostname outright; `/gl` and `/es` answering 200 refuted that. Then I read
a 200-on-invalid against 400-on-valid as a mystery; it was the 303 of a successful submission being
followed into `http://`.** **Neither was found by re-reading — only by refusing to follow
redirects and printing every hop with its host.**

**The conduct this requires is narrow and it is not a bypass:** *read the `Location`, raise
`http://` back to `https://`, and re-request.* **No control of the site is disabled; we decline only
to be downgraded.**

### `robots.txt` is Drupal's stock file, which is a fact about the CMS and not about the board

**34 `Disallow` and 18 `Allow`, byte for byte the file Drupal core ships.** *My first reading of the
counts was that someone had carved paths out deliberately — a non-empty `Allow` set is unusual in
this campaign. That reading is wrong:* **nobody carved anything, and the file therefore expresses no
editorial intention about offers at all.**

*One line still had to be checked rather than assumed:* **`Disallow: /search/` is Drupal's own
search path, and had the offers search lived under it the route would have been refused in
writing** — borne 1, which blocks every route. **It does not: the search is at
`/gl/demandantes/busca-emprego/…`, and the guard returns `allowed=True` on the exact path while
correctly returning `allowed=False` on `/search/node`.** *The rule was exercised in both
directions, which is the only way a guard says anything.*

### A sitemap that nobody declared, pointing at a host that does not exist

| what | what it says |
| :-- | :-- |
| `robots.txt` | declares **no** sitemap |
| `/sitemap.xml` | answers **200**, 124 029 B, 286 `<loc>`, **286 `lastmod`** |
| the 286 `<loc>` | all on **`speg15.xunta.gal`** — **no DNS on 1.1.1.1 or 8.8.8.8** |
| the 286 paths | institutional pages; **not one is an advert** |

**So the enumerator is present, undeclared, well-formed and complete — and every row names a host
that cannot be resolved.** *The paths are right; the host is wrong, baked in from the site's own
base-URL configuration.* **A walker that follows `<loc>` verbatim gets 286 DNS failures and
concludes the board is dead.**

> *This is the fourth distinct way an offers sitemap has failed to be a witness in this campaign,
> and the four do not overlap:* **Manfred's `lastmod` spans six years; Portalento carries no
> `lastmod` at all; Feina Activa's sitemap is DECLARED and answers 404; this one is UNDECLARED,
> answers 200, and names an unresolvable host.** *A sitemap enumerates. It never attests.*

### The contact exposure is total, and the obvious rule would make us lie 297 times

**297 of 297 offers carry `Medio de Contacto`.** *The board announces this itself on the search
page: «&nbsp;No detalle da oferta aparecerán, ademais, os datos de contacto&nbsp;».* **206 of the 297
carry a labelled `Teléfono`, and there are 17 distinct e-mail addresses.** *So withholding is not an
edge case on this board; it is the shape of every record.*

**And the rule must be anchored on the board's own label.** *A nine-digit Spanish-mobile pattern
matches 547 times — and 297 of those 547 are a single value: the Xunta's public **012** helpline,
repeated once per offer in the boilerplate that tells the candidate how to apply.*

> **Withholding a number that is published in order to be called does not protect anyone, and it
> makes `withheld_fields` claim 297 withholdings that nobody ever posted** — *the exact defect of
> «&nbsp;declaring we withheld what nobody deposited&nbsp;», at a scale larger than the real contacts it
> would be hiding.*

*And the shape rule's surplus is not all helpline:* **547 − 297 = 250 remain against 206
label-anchored, and those 250 are NOT established to be phone numbers.** *That gap is named here
rather than resolved, because resolving it needs the per-offer detail pages and this is a
measurement.*

### What an adapter would do

```
route   : http — ONE POST to …/busca-emprego-en-galicia?ajax_form=1 with
          selector_provincia=1 («Ver todas»), selector_orden=4 («Data»),
          form_build_id + form_id harvested from the page in the same pass.
          2 s pace (no Crawl-delay written). 297 offers for one request.
FIRST   : do NOT follow the site's redirects into `http://` — raise them back to
          `https://`, or the walk ends on a 400 that looks like an outage.
carries : the identifier (NN/YYYY/NNNN), the occupation, the locality, the date,
          and the free-text «Detalles» with its stated requirements
NEVER   : the contacts. 297/297 carry one, so the withholding rule runs BEFORE
          any extraction — and it is anchored on «Medio de Contacto: Teléfono»,
          never on nine digits, or it withholds the public 012 line 297 times
          and declares a discretion it never exercised
no count: the board states no total; 297 is ours, agreed by two enumerators
```

### A tooling gap this board is the first to hit — CLOSED THE SAME DAY (#999)

**`bin/fetch-body.py` could only GET** — no `--data`, no `--method`. *This was the first board of
the campaign whose search is a POST, so the repository's own disciplined fetcher could not measure
it.* **The single POST was therefore made by a scratchpad client that reproduces its four
disciplines explicitly** — guard on the exact URL, declared identity from `_ua.UA`, the HTTP code
tested, and provenance written beside the body — *rather than quietly dropping them, which is what
an ad-hoc script does by default.* **Reported rather than patched: `fetch-body.py` is shared
tooling.**

**And then the tool learned to POST — #999, the same day — so this measurement was RETAKEN with
it, end to end:**

```
GET  …/busca-emprego-en-galicia                        200   32 811 B   form_build_id harvested
POST …/busca-emprego-en-galicia?ajax_form=1            200  777 851 B   --method POST --form ×4
     insert command                                         478 961 characters of table
     597 <tr>  ·  297 distinct offer identifiers           equal to the hand measurement
```

**Every figure equals the one taken by hand**, which is the only reason this paragraph is a
corroboration rather than a second reading: *a tool and a scratchpad client agreeing on 777 851
bytes, 597 rows and 297 identifiers is a pair of provenances, not one claim twice.*

**And the provenance now names what was SENT without naming the sender** — `method`, the field
names, their value lengths, and a digest **over the names**; no value, and deliberately no digest
of the body, since an md5 of `q=<one word>` is a dictionary lookup. *A POST body is the first thing
in that tool that could carry a candidate's own search.*

> **One trap met on the way, and it is this card's own family.** The 777 851 bytes are Drupal's
> AJAX JSON, so the table's HTML is **escaped inside it**: every `<` arrives as a JSON `\uXXXX`
> escape, so a search for the literal `<tr` finds **0** in the raw body while the escaped form
> finds **597**. A first count on the raw text
> returned **zero offers** on a body carrying 297 — *«a count taken on the wrong FORM of the string
> returns zero and reads exactly like a route that carries nothing»*, which is why the figures
> above are taken after `json.loads`.

### What this card does NOT say

**It does not say 297 is the size of the Galician market, nor that the 297 are all open.** *The
column `Data` is a date the board prints, not a status, and no offer states that it is open.*
**What is established is narrow and dated: on 2026-10-05, one POST returned 297 distinct offer
identifiers, agreed by two enumerators on the same page.**

**Measured 2026-10-05 by the declared client, the guard taken on EACH host form and EACH exact path
in a turn distinct from the retrieval, `bin/fetch-body.py` for the GETs, DNS on two public
resolvers, redirect chain read hop by hop without following.** *A measurement, not an adapter.*

```
_robots.verdict('emprego.xunta.gal')   state: read,     certain: True,  2 027 B, 34 Disallow / 18 Allow
_robots.verdict('emprego.xunta.es')    state: no-rules, certain: False
allowed('emprego.xunta.gal', '/gl/demandantes/busca-emprego/busca-emprego-en-galicia')  True
allowed('emprego.xunta.gal', '/search/node')                            False  (rule '/search/')
dig @1.1.1.1 / @8.8.8.8  emprego.xunta.gal  ->  85.91.64.105  (identique)
dig @1.1.1.1 / @8.8.8.8  speg15.xunta.gal   ->  AUCUNE REPONSE des deux cotes
GET  /robots.txt · /sitemap.xml · /gl/buscar-emprego-en-galicia          200
GET  /  ->  301 http://…/gl  ->  301 http://…/gl/  ->  400
POST /gl/demandantes/busca-emprego/busca-emprego-en-galicia?ajax_form=1  200, 777 851 B
```

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

> «é susceptible de reutilización, quedando autorizada a súa reprodución total ou parcial, modificación, distribución e comunicación, para usos comerciais e non comerciais»

In English: the information may be reused, reproduced, changed and distributed, commercially or not, with the source named and
without distorting it. No robot is named.
