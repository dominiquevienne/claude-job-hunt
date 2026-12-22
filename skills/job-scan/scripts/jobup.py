#!/usr/bin/env python3
"""Sweep jobup.ch and jobs.ch over plain HTTP — no browser, no cookie, no login.

**The adapter files made the Chrome extension a prerequisite**, so a user
without it had no Swiss sweep at all, on the two largest boards in this
repository. Measured 2026-09-02: twelve ads and three listing pages answer
`200` to a plain request, and **the structured data is in the HTML that
arrives**. Issue #68.

WHERE THE DATA IS, WHICH IS NOT WHERE THE ISSUE EXPECTED IT. The listing page
carries **one `JobPosting` per card**, wrapped in an `ItemList`:

    {"@type": "ItemList", "itemListElement":
       [{"@type": "ListItem", "position": 1,
         "item": {"@type": "JobPosting", …}}, …]}

and those carry **title, employer, date, employment type, url, identifier and
the location** — `addressLocality` filled on 13 of 20. The ad page was then read
as carrying no location (`addressLocality` empty on 12 of 12). **It does carry one
since measured (#2102, 2026-12-10): the town is in `addressLocality` or in
`addressRegion`, one of the two on 20 ads out of 20.**

*(`_ldjson.py` unwraps `ItemList` because of this: it previously saw zero
postings on a page holding twenty.)*

**THAT JSON-LD IS GONE SINCE 2026-11-26, AND THE LIST NOW COMES FROM THE PAGE'S
STATE OBJECT — #1390, measured 2026-12-02 through `bin/fetch-body.py`.** Both
hosts: **0** `JobPosting` and **0** `ItemList` on a listing page, every term
exiting 6. The cards are in `__INIT__` → `vacancy.results.main.results`, twenty a
page, with `meta.totalHits` and `meta.numPages`. Measured on jobup `developpeur`:
20 + 6 over two pages, 0 overlap, 26 distinct, `totalHits` 26; jobs.ch
`entwickler`: 20 for 522; jobup `Laravel`: 4 for 4. **The JSON-LD reader stays as
the FALLBACK**, read only when the state object is absent or unreadable, so the
day it returns nothing has to be rewritten.

**WHAT THE STATE CARRIES AND THE JSON-LD DID NOT, AND WHAT WE DO NOT EMIT.** It
has `employmentTypeIds` (opaque numbers — the mapping to a label is not
published, so `employment_type` is `None` on this path and the ids travel raw)
and `employmentGrades` (the workload). It ALSO carries `contacts` and a
`street` in `locations[]`: **neither is ever emitted** — a row carries the
town, the canton and the country, never a premises address or a person.

**AND THE TOTAL IS THE ONE SERVED TO OUR CLIENT, NOT ESTABLISHED AS THE
BOARD'S.** The page labels us `clientClassification: "bot"`; the reporter of
#1390 saw **127** hits for a query that showed **240** in a browser labelled
`"human"`. Whether the `bot` set is reduced is NOT established, and we do NOT
change our identity to find out — it is our declaration, and the second bound
forbids defeating a sort. So `totalHits` is a witness of shortfall **within what
we are served**, and every run prints the classification it was given.

TWO THINGS THE LISTING DOES NOT CARRY: the full description and any salary.
The description is on the ad page, in its own `JobPosting`, 1 443 to 6 247
characters. `--with-description` fetches it, one request per ad.

A PROMOTED CARD IS REPEATED ACROSS PAGES. Measured: one ad sat at position 13
of page 1 **and position 1 of page 2**. So ids are deduplicated and the repeats
are counted out loud — **but a repeat is not a pagination failure**, and the
two are told apart: a page whose ids are *entirely* contained in what came
before has not advanced (exit 6), while a handful of repeats is paid placement.

AND AN AD URL ANSWERS IN FOUR WAYS, WHICH `ad` READS BEFORE ITS BODY.
`shared/boards/jobup.md` has the table: `410` is gone and still serves the ad's
own block, an expired ad **redirects to its trade's category page** carrying
twenty valid postings and no mention of the job, `404` never existed, and only
a plain `200` is the advert. **The block count decides none of it** (#88).

AND THE LIST CAN BE A CACHED BODY OLDER THAN THE SWEEP ITSELF — #1260, measured
2026-11-04. Both hosts answer `Vary: Accept-Encoding`, so their CDN keys its
cache per encoding variant, and this adapter asked for `identity` (#71) — a
variant that, ON THIS HOST, nothing ever refreshed. Ten
listing keys at one edge POP: the eight served from cache all carried `Age`
**51.6 h**, to a tenth of an hour, which is one snapshot written at one instant
— our own sweep two days earlier. On gzip, eight of the ten reads were MISSES,
so the origin's own answer; **ONE uncontaminated HIT at `Age` 11.5 h** says real
traffic reaches that variant, and the other HIT was our own write minutes
earlier. One specimen either way. Status 200, `exit 0`, "ended by itself", well-formed ads: **three daily
sweeps running with no new advertisement at all, and the only symptom was an
absence.**

**THE CASE WAS A RED HERRING AND IT LOOKED LIKE THE CAUSE.** The issue reported
`Chef de projet` frozen where `chef de projet` was fresh, and lowercasing the
term was the suggested fix. It would have bought one day: changing any
character makes a NEW key whose `identity` variant is not populated yet, so a
MISS, so fresh — and `Chef de Projet` and `CHEF DE PROJET`, both CAPITALISED,
measured fresh the same minute. A fixed key freezes as soon as our own sweep
populates it, whatever its case.

**AND THE FAILURE MODE IS NOT "identity VERSUS gzip", which is the part that
outlives the specimen.** Four cells measured 2026-11-04, the jobs.ch pair and the
stale gzip hit reported by a peer: jobup/`identity` a HIT 51.6 h stale;
jobup/gzip five HIT and five MISS, one hit serving **11 ads where a fresh key
served 12**, the twelfth published before both reads; jobs.ch/`identity` a HIT
**fresh to the second** across three keys; jobs.ch/gzip a MISS. So `identity` is
not inherently cold — **the defect is a HIT ON A LONG-LIVED ENTRY**, and whether
we land on one depends on the keyspace we inhabit and on each key's own traffic,
neither of which we control or can predict, since the four cells behave
differently under the same declared configuration. **Switching the encoding is a
move to a keyspace that is better today, not a repair of the mechanism** — right
to do, and it closes nothing. Which is why the guard is not this remedy's belt:
it IS the remedy.

So the request asks for gzip and `decompress_body` undoes it, the size reserve
of #71 being honoured on the DECOMPRESSED body; and **because that remedy could
go stale in its turn, the symptom has its own guard**: a page served from cache
older than `MAX_BODY_AGE` makes the run exit `EXIT_STALE` after its rows are on
stdout, saying which page and what age. The witness is the `Age` the host
declares, never a publication date — page 1 is sorted by RELEVANCE, and
`Laravel` and `Symfony` carry a newest ad of 30.10 and 19.10 on BOTH variants,
so a date-based guard would redden on correct data.

    jobup.py search --site jobup --term developpeur --pages 2
    jobup.py search --site jobs-ch --term entwickler --location Bern
    jobup.py ad --url https://www.jobup.ch/fr/emplois/detail/<uuid>/
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from _decode import decode_body, decompress_body
from _ldjson import label, one, postings

from _locations import drop_report

from _robots import allowed as robots_allowed, full_path
from _robots import verdict as robots_verdict

from _zero import empty_first_page, zero_note
from _open import kept_zero, stated_zero

SITES = {
    "jobup": {"host": "www.jobup.ch", "path": "/fr/emplois/",
              "detail": "/fr/emplois/detail/"},
    "jobs-ch": {"host": "www.jobs.ch", "path": "/de/stellenangebote/",
                "detail": "/de/stellenangebote/detail/"},
}
from _ua import UA
from _withheld import present, withheld_a_contact
import _cache_age
import _refusal  # #2273: the publisher refuses in words, so it is asked before anything is sent
import _gated  # #1607: redirects follow only where the rules allow the target

DEFAULT_SITE = "jobup"
# **#1398 — the keys every record of a working run carries**, read by `_contract` from
# this source. Both readers write them: `card()` from the JSON-LD and `card_init()` from
# `__INIT__`. A run whose records leave one of them empty everywhere is a degraded read.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id")}
EXIT_PARTIAL = 6
# **5, et il est DECLARE parce qu un code hors contrat se lit comme le voisin le
# plus proche.** Le contrat de ces adaptateurs, mesure sur les 238 du depot par
# l arbre et non au grep : 2 casse, 3 disparu, 6 partiel, 7 refuse, 8 inconnu.
# Le 9 porte DEJA deux sens ailleurs (`EXIT_PACED`, `EXIT_NEEDS_BROWSER`), donc
# un troisieme y serait pire que l invention ; le 5 est libre chez les
# adaptateurs. Il dit : les lignes sur stdout sont bonnes, et la liste d ou
# elles sortent n est pas celle d aujourd hui.
EXIT_STALE = 5
# **24 h, et le seuil est pose DANS UN FOSSE MESURE, pas choisi.** 2026-11-04,
# dix cles de liste au meme POP d edge : les huit servies depuis le cache sous
# `Accept-Encoding: identity` portaient toutes `Age` 51.6 h — a un dixieme d
# heure pres, donc UN instantane — pendant que les memes URL en gzip allaient de
# un seul HIT NON CONTAMINE, a 11.5 h — les huit autres lectures gzip etaient
# des MISS, donc notre propre ecriture, donc muettes sur la chaleur de la
# variante. **UN specimen, et le fosse ne porte donc pas le seuil.**
# **ET LA LIGNE SOUS LE SEUIL SORTIRA SOUVENT, CE QUI N EST PAS UN DEFAUT DE
# CALIBRAGE : cinq entrees ORGANIQUES sur cinq ont ete mesurees perimees de deux a
# six jours sur cet hote.** `shared/boards/jobup.md` porte les cinq et dit pourquoi
# la ligne tire si souvent — a lire AVANT de monter ce seuil, qui eteindrait le seul
# temoin que nous ayons du defaut au lieu de le reduire.
# **SA RAISON EST L USAGE, et c est la seule qui tienne :** un balayage quotidien ne
# peut rien apprendre d un corps plus vieux que son propre intervalle — c est
# exactement le symptome de #1260, trois balayages sans une annonce neuve.
MAX_BODY_AGE = 86400


def cache_age(headers):
    """`(secondes, hit)` — quel age a le corps que cette reponse portait. #1260.

    `secondes` sort de l en-tete `Age`, `None` quand il est absent ou illisible ;
    `hit` dit si l edge l a servi depuis son cache.

    **UN `Age` ABSENT N EST PAS UN INCONNU QUAND IL N Y A PAS DE HIT :** sur un
    MISS il n y en a pas, et le corps vient de l origine — donc frais par
    construction. Le seul cas illisible est un `Age` qu on ne sait pas lire sur
    une reponse qui dit `Hit`, et celui-la se DIT au lieu d etre compte d un cote
    ou de l autre : l ignorance ne libere pas, et elle n accuse pas non plus.

    **Et ce temoin est le bon parce qu un grand `Age` ne peut pas etre la par
    accident** — c est l hote qui declare l age de ce qu il vient d envoyer. La
    date de l annonce la plus recente, elle, ne tranche RIEN : la page 1 est
    triee par PERTINENCE, et mesure le 2026-11-04 sur `Laravel` et `Symfony`,
    les deux variantes rendaient une annonce la plus recente du 30.10 et du
    19.10 — des listes legitimement maigres. Une garde batie sur cette date
    aurait rougi sur du correct.
    """
    if headers is None:
        return None, False
    def champ(nom):
        try:
            return (headers.get(nom) or headers.get(nom.lower())
                    or headers.get(nom.upper()))
        except AttributeError:          # quelque chose sans `.get`
            return None
    brut = champ("Age")
    try:
        sec = int(str(brut).strip()) if brut is not None else None
    except ValueError:
        sec = None
    return sec, "hit" in (champ("X-Cache") or "").lower()


# The listing route that was fresh while this one was not (#2102), per site: measured on
# jobup only, so jobs.ch names none.
FRESH_ROUTE = {
    "jobup": "shared/boards/jobup.md § «When the list is stale: read it in the browser»",
}


def fresh_route(site):
    """The sentence that sends a stale run to the route that works, or says there is none. #2102, #2686."""
    where = FRESH_ROUTE.get(site)
    return (f" **A fresh list is readable in a browser tab**: {where}." if where else
            f" **No fresh route is established for {site}** (#2686): its latest advertisements "
            f"are missing from this run, and the report must say so.")


def age_bound(fraicheur):
    """What the cache ages of the pages READ allow one to say of the WHOLE output. #2102.

    `fraicheur` is `[(page, seconds or None, hit)]`. **The pages of one search do not
    have the same age**: measured 2026-12-10 on three terms out of three, page 1 at
    48.8 h beside page 2 at 74.2 h. An advertisement published 60 h ago can then be on
    the first and not on the second, so the OLDEST age bounds its own page only, and
    what bounds the output is the YOUNGEST. A page that came from the origin has age 0;
    a page from the cache with no readable `Age` is unknown, and then nothing bounds
    the output: in both cases no whole-output sentence is said.
    """
    ages = [(p, (a or 0) if (a is not None or not h) else None)
            for p, a, h in fraicheur]
    par_page = ", ".join(
        f"page {p} " + ("unknown" if a is None else
                        f"{a / 3600.0:.1f} h" if a else "from the origin")
        for p, a in ages)
    borne = (None if not ages or any(a is None for _p, a in ages)
             else min(a for _p, a in ages))
    if borne:
        dit = (f"**Nothing published in the last {borne / 3600.0:.1f} h can be in "
               f"this output**")
        if len({a for _p, a in ages}) > 1:
            dit += (" — the age of the YOUNGEST page; an older page also lacks "
                    "whatever was published since its own age")
    else:
        dit = ("**No single bound holds for the whole output**: a page served from "
               "the cache lacks what was published since its own age, and the "
               "other page(s) do not share that limit")
    return f"Age by page: {par_page}. {dit}"


REFUSED = {"board": "jobup", "host": "www.jobup.ch", "by": "terms", "clause": "article 7",
           "says": "utiliser des outils d’automatisation, des scripts, des bots ou d’autres outils pour automatiser des "
                   "processus ou accéder aux services (sauf via les outils officiels fournis par JobCloud)",
           "means": "users must never use automation tools, scripts, bots or other tools to automate processes or to access "
                   "the services, except JobCloud's own official tools",
           "boards": {"www.jobup.ch": "jobup", "www.jobs.ch": "jobs-ch"},
           "note": "the same list in German for jobs.ch: https://www.jobs.ch/de/nutzungsbedingungen/",
           "at": "https://www.jobup.ch/fr/conditions-utilisation/", "read": "2026-12-10"}


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


# **The tag named one of the two boards this adapter reads, always.** Running
# `--site jobs-ch` printed `[jobup] 20 ad(s) …` while the records carried
# `jobs-ch:` ids and `www.jobs.ch` URLs — the data was right and every
# sentence about it was wrong. A reader checks the sentence. Issue #129's
# shape, on the tag itself.
_TAG = "jobup"


def note(msg):
    print(f"[{_TAG}] {msg}", file=sys.stderr)


def gate(url):
    """Ask on the exact URL, at the point every request passes. #176.

    **This module decided on `verdict(host)["sweep"]` and nothing else.**
    `sweep` answers *is this host closed in one block* under `OUR_AGENTS` —
    six names a site may use **about** us, four of which we never send. So the
    owner's decision of 2026-09-07, that a named refusal binds only the token
    it names, reached `allowed()` and reached this module not at all.

    **And a sweep verdict is not a path verdict.** `hiringcafe.com` answers
    `sweep: True` above its own reason — *"this host refuses 17 path(s) to
    `*`"* — so deciding on `sweep` alone fetches paths the rules close.

    The pre-flight `sweep` check stays where it is: it is a **report** about
    the host, and this is the **decision** about the path.
    """
    parts = urllib.parse.urlsplit(url)
    if not parts.netloc:
        return
    _refusal.stop(REFUSED, parts.netloc)
    a = robots_allowed(parts.netloc, full_path(parts))
    # An unknown is not a refusal, and `not None` is `True` for both.
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", 8)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", 7)


def get(url):
    """`(status, body, landed, headers)`. **Where it landed is half the signal,
    and how OLD the body is turned out to be the other half (#1260).**

    **This string used to sit AFTER the `gate(url)` call**, which made it a
    no-op expression and `get.__doc__` `None`: the contract of this function
    was written nowhere a reader could reach it. It moves up here with the
    arity it now has to describe.
    """
    gate(url)
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        # **gzip, and the reason is a CACHE and not a size — #1260.** #71 asked
        # for `identity` so that one body would have one size rather than two.
        # But both hosts answer `Vary: Accept-Encoding`, so their CDN keys its
        # cache **per encoding variant**, and we were the only client of the
        # `identity` variant — nothing on earth refreshed it. Measured
        # 2026-11-04 at one edge POP: eight listing keys served from cache at
        # `Age` **51.6 h** each, to a tenth of an hour, so one snapshot written
        # at one instant (our own sweep two days earlier). On gzip, eight of
        # ten reads were MISSES — our own writes, so mute on warmth — and the
        # ONE uncontaminated HIT was at `Age` 11.5 h. **The size reserve of #71 is
        # honoured by DECOMPRESSING and measuring the result** — the two
        # variants carry the same content, measured: on the two keys our sweeps
        # had not populated, the stated totals matched to the unit.
        #
        # **And no `br`:** the standard library cannot decode it, and
        # `decompress_body` refuses rather than hand back bytes that would be
        # read one layer down as a charset fault.
        "Accept-Encoding": "gzip, deflate",
        "Accept": "text/html,application/xhtml+xml",
    })
    try:
        with _gated.urlopen(req, timeout=45) as r:
            # A failure to decompress raises `BadGzipFile`, which IS an
            # `OSError`, so it lands in the clause below and dies naming the
            # URL. It does not fall through as unreadable bytes.
            raw = decompress_body(r.read(), r.headers)
            return (r.getcode(), decode_body(raw, r.headers)[0], r.geturl(),
                    r.headers)
    except urllib.error.HTTPError as e:
        raw = decompress_body(e.read(), e.headers)
        return (e.code, decode_body(raw, e.headers)[0],
                getattr(e, "url", url), e.headers)
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {e}")


def card(site, p):
    """One row, from the listing's own JobPosting. Values, never keys."""
    ident = one(p.get("identifier")).get("value")
    org = one(p.get("hiringOrganization"))
    addr = one(one(p.get("jobLocation")).get("address"))
    sal = one(p.get("baseSalary"))
    amount = one(sal.get("value"))
    # **The salary block is a shell.** Served as MonetaryAmount + an empty
    # QuantitativeValue on every ad measured: counting the key gives 100%,
    # counting the value gives 25% (#67).
    figure = amount.get("value") or amount.get("minValue") or amount.get("maxValue")
    return {
        "id": ident,
        "ledger_id": f"{site}:{ident}",
        "url": p.get("url"),
        "title": p.get("title"),
        "company": org.get("name"),
        # The ad page fills `addressLocality` OR `addressRegion` with the town, 12 and 8
        # of 20 ads on 2026-12-10; reading the first alone lost the place (#2102).
        "location_text": addr.get("addressLocality") or addr.get("addressRegion"),
        "country": addr.get("addressCountry"),
        "posted": p.get("datePosted"),
        "employment_type": label(p.get("employmentType")),
        "salary_stated": bool(figure),
        "salary_value": figure,
        "salary_currency": sal.get("currency"),
        "listing_source": "json-ld",
    }


def init_state(body):
    """`vacancy.results.main` from the page's `__INIT__` object, or `None`. #1390.

    **`None` means UNREADABLE, never empty**: no `__INIT__`, a body that does not
    decode from the first `{` after it, or a state without the listing branch.
    An empty listing is a dict whose `results` is `[]` — and the caller tells
    the two apart by `meta.totalHits`, which comes from the site and not from
    our extraction.
    """
    k = (body or "").find("__INIT__")
    if k < 0:
        return None
    i = body.find("{", k)
    if i < 0:
        return None
    try:
        d, _end = json.JSONDecoder().raw_decode(body, i)
    except ValueError:
        return None
    try:
        main = d["vacancy"]["results"]["main"]
    except (KeyError, TypeError):
        return None
    if not isinstance(main, dict) or not isinstance(main.get("results"), list):
        return None
    return main


def init_total(main):
    """`meta.totalHits`, the site's count — `None` when absent or not an int."""
    t = (main.get("meta") or {}).get("totalHits") if main else None
    return t if isinstance(t, int) and not isinstance(t, bool) else None


CLIENT_CLASS = re.compile(r'"clientClassification"\s*:\s*"([^"]*)"')


def client_class(body):
    """How the page classified the client it served — `bot` for us, measured."""
    m = CLIENT_CLASS.search(body or "")
    return m.group(1) if m else None


# #1321: what a `__INIT__` card carried that its row does not — a contact on the card and
# the street of the premises — named on the card itself, so an empty block declares nothing.
INIT_WITHHELD = {
    "contact:e-mail": [("contacts", "email")],
    "contact:telephone": [("contacts", "phone")],
    "premises:street": [("locations", "street")],
}


def card_init(site, r):
    """One row from a card of `__INIT__`. Values, never keys — and never the
    `contacts` nor the `street` the state also carries (#1390) — and the row names
    them in `withheld_fields` when the card filled them (#1321)."""
    cfg = SITES[site]
    ident = r.get("id")
    locs = [x for x in (r.get("locations") or []) if isinstance(x, dict)]
    first = locs[0] if locs else {}
    sal = (r.get("salary") or {}) if isinstance(r.get("salary"), dict) else {}
    rng = sal.get("range") if isinstance(sal.get("range"), dict) else {}
    figure = rng.get("minValue") or rng.get("maxValue")
    grades = [g for g in (r.get("employmentGrades") or [])
              if isinstance(g, (int, float))]
    row = {
        "id": ident,
        "ledger_id": f"{site}:{ident}",
        "url": f"https://{cfg['host']}{cfg['detail']}{ident}/" if ident else None,
        "title": r.get("title"),
        "company": (r.get("company") or {}).get("name"),
        "location_text": r.get("place") or first.get("city"),
        "canton": first.get("cantonCode"),
        "country": first.get("countryCode"),
        "posted": r.get("publicationDate"),
        "posted_initial": r.get("initialPublicationDate"),
        # the ids are not published with their labels: raw, and no label invented
        "employment_type": None,
        "employment_type_ids": r.get("employmentTypeIds") or [],
        "workload": (f"{min(grades):g}-{max(grades):g}%" if grades else None),
        "active": r.get("isActive"),
        "salary_stated": bool(figure),
        "salary_value": figure,
        "salary_max": rng.get("maxValue"),
        "salary_currency": sal.get("currency"),
        "salary_unit": sal.get("unit"),
        "listing_source": "__INIT__",
    }
    held = present(r, INIT_WITHHELD)
    if held:
        row["withheld_fields"] = held
        if withheld_a_contact(held):
            row["contacts_withheld"] = True
    return row


def resolve_site(chosen):
    """`(site, message_or_None)` — the default, and whether to say so.

    **A pure function on purpose.** The announcement used to sit inline, and a
    test could only assert *where* the line was written, never *when* it runs.
    A `if True:` nested in the same span kept it in place and fired it on every
    call, and the check stayed green: it was reading position, not condition.
    **Here the condition is the return value**, so a case can call it twice and
    compare.
    """
    if chosen is not None:
        return chosen, None
    return DEFAULT_SITE, (
        f"no --site given, reading **{SITES[DEFAULT_SITE]['host']}**. This "
        f"adapter serves {len(SITES)} boards ({', '.join(sorted(SITES))}) and "
        f"defaults to `{DEFAULT_SITE}` — **if you meant the other one, say "
        f"so**: the records would carry `{DEFAULT_SITE}:` ids and look like a "
        f"normal answer.")


# **LE COMPTE QUI NE VIENT PAS DE NOTRE PROPRE EXTRACTION — #924.** Les deux hotes
# impriment leur total dans un attribut : `data-cy="total-hits" title="36 offres
# d'emploi"`. Mesure du 2026-10-05 : jobup `"Laravel"` -> 4 annonces pour un total
# annonce de 4 ; jobup `developpeur` -> 20 pour 36 ; jobs.ch `entwickler` -> 20 pour
# 511. **C'est ce temoin qui separe «la marche est finie» de «la pagination est
# bloquee»**, la ou une page courte ne separe rien.
#
# **ET CE N'EST PAS `numberOfItems` DE L'`ItemList`, qui est un piege.** Sur la requete
# etroite il vaut 4 et egale le total ; sur la large il vaut **20** quand le total est
# **36** — c'est le compte DE LA PAGE, donc notre propre extraction sous un autre nom.
# Il aurait eu l'air juste sur le cas qui a motive l'issue.
TOTAL_HITS = re.compile(r'data-cy="total-hits"[^>]*title="\s*([\d\u00a0\u202f \']+)', re.I)

# Mesuree, plus inferee : la requete large rend 20 annonces en page 1 pour 36 au total,
# donc une page pleine en porte 20. L'issue la donnait comme deduite de 11 recherches.
PAGE_FULL = 20


def stated_total(body):
    """The total the site prints beside its results — or None when unreadable."""
    m = TOTAL_HITS.search(body or "")
    if not m:
        return None
    try:
        return int(re.sub(r"[^\d]", "", m.group(1)))
    except ValueError:
        return None


def cmd_search(a):
    # **An invocation that cannot return anything must not be accepted.**
    # `search` with no filter fetches the bare listing, which serves no
    # structured data at all — measured 2026-09-03: `/fr/emplois/` is 275 kB
    # with **zero** `JobPosting`, while `?term=developpeur` is 534 kB with
    # **22**. So a filterless run returned zero, reliably, and the zero was
    # read as the board being empty. **A tool that accepts a call which cannot
    # succeed manufactures false results.** Issue #126.
    if not (a.term or a.location):
        die("give --term, or --location, or both.\n"
            "  **A zero from the unfiltered listing cannot be read**, and "
            "that is the reason — not that it is always empty.\n"
            "  Measured 2026-09-03: `/fr/emplois/` was 275 kB with **zero** "
            "`JobPosting`, against 534 kB and 22 for `?term=developpeur`. "
            "**Measured again 2026-09-04, the same URL carried 20** — and so "
            "did `jobs.ch`'s. **Two observations a day apart, opposite, and "
            "nothing here can tell a deployment from an intermittency.**\n"
            "  So the refusal stands on what holds either way: **a count "
            "taken from this URL means one thing today and another "
            "yesterday**, and a zero from it was already read once as a dead "
            "board — this board, this repository, #122. A filter makes the "
            "answer interpretable. No request was made.", 2)

    global _TAG
    # **`--site` used to default silently to `jobup`.** Two boards share this
    # adapter, and somebody who enabled jobs.ch and typed the general form got
    # twenty jobup.ch advertisements, HTTP 200, no warning — the `ledger_id`
    # prefix was the only tell, and it is in the JSON, not in the message.
    #
    # **The default still holds; it no longer holds quietly.** The line is
    # printed only when nobody chose, because a warning that fires on correct
    # use is noise.
    a.site, said = resolve_site(a.site)
    if said:
        note(said)
    _TAG = a.site
    site = SITES[a.site]
    _refusal.stop(REFUSED, site["host"])       # before the rules file is read
    v = robots_verdict(site["host"])
    if not v["sweep"]:
        die(f"{site['host']}: {v['reason']}", 8 if v["sweep"] is None else 7)
    seen, rows, repeats, partial = set(), [], 0, False
    board_total, pages_read, last_page, ended = None, 0, 0, "capped"
    sources, classe = set(), None
    witnessed = False          # #2366: the zero below has a witness, so the launcher reads it as one
    # (page, age en secondes ou None, servi depuis le cache) — #1260
    fraicheur = []
    for page in range(1, a.pages + 1):
        # **`location` goes into the URL.** It used to be applied only after
        # the fetch, by `drop_report`, so `--location Lausanne` alone
        # requested the *unfiltered* listing — zero results — and then
        # filtered nothing. The site accepts it: `?location=Lausanne` answers
        # with 22 `JobPosting` on jobup. Issue #126.
        q = {}
        if a.term:
            q["term"] = a.term
        if a.location:
            q["location"] = a.location
        if page > 1:
            q["page"] = page
        url = f"https://{site['host']}{site['path']}?" + urllib.parse.urlencode(q)
        status, body, _, entetes = get(url)
        age, depuis_cache = cache_age(entetes)
        fraicheur.append((page, age, depuis_cache))
        if status != 200:
            die(f"{url}: HTTP {status}")
        pages_read = page
        etat = init_state(body)
        if page == 1:
            classe = client_class(body)
            # the state's own count first; the rendered attribute is the SAME
            # count printed again (26/26, 522/522, 4/4 measured), so the
            # fallback, never a second witness
            board_total = init_total(etat)
            if board_total is None:
                board_total = stated_total(body)
        if etat is not None:
            found = [r for r in etat["results"] if isinstance(r, dict)]
            sources.add("__INIT__")
        else:
            found = postings(body)
            sources.add("json-ld")
        if not found and page == 1 and etat is not None and init_total(etat) == 0:
            # **A zero WITH the site's own count is readable** — `totalHits` 0
            # does not come from our extraction. Said as a zero, exit 0.
            note(f"page 1: the site states 0 hits for this query, served to a client classified `{classe}`; "
                 + stated_zero("the page's state gives `totalHits` 0"))   # #2366
            witnessed = True
            break
        if not found and page == 1:
            # #181: page 1 with no JobPosting used to print the three-causes
            # sentence below and exit 0 with an empty stdout — the admission
            # on stderr, the verdict on the exit code, and the exit code said
            # fine. Page 1 is INDETERMINATE, exit 6, size beside the zero.
            die(empty_first_page(a.site, body, "JobPosting",
                                 what_asked=", ".join(f"{k}={v!r}" for k, v in
                                                      (("term", a.term), ("location", a.location)) if v) or None), 6)
        if not found:
            # **Three causes, and the message used to name two.** The one
            # it left out is the one that produced a false report of a dead
            # board: a query this site does not answer with structured data.
            # Naming two of three is not a false statement, and it had the
            # same effect as one — it pointed at "the board is broken".
            # Issue #126.
            asked = ", ".join(f"{k}={v!r}" for k, v in
                              (("term", a.term), ("location", a.location))
                              if v) or "nothing"
            note(f"page {page} carried no JobPosting — stopping. "
                 f"**Three things look like this and they are not the "
                 f"same.** (1) The end of the results. (2) A reading failure "
                 f"— the markup changed and a page with cards is being "
                 f"misread. (3) **A query this site did not answer with "
                 f"structured data**: you asked for {asked}. On "
                 f"{site['host']}, `location` alone is honoured by jobup and "
                 f"**not** by jobs.ch — `?location=` and the bare URL return "
                 f"byte-identical pages there. **And the unfiltered listing "
                 f"has been measured both ways within a day** (#126), so a "
                 f"zero from it dates faster than a card can record it. Try "
                 f"a `--term` before reading this as an empty board.")
            break
        ids = ({r.get("id") for r in found} if etat is not None else
               {one(p.get("identifier")).get("value") for p in found})
        # Entirely repeated → the pagination did not advance. A few repeats →
        # paid placement, which is what a promoted card looks like.
        if ids and ids <= seen:
            # **The sentence was right and the behaviour contradicted it.**
            # `sys.exit` here left the loop *and* skipped the print stage
            # below, so the run announced "N row(s) so far and they are good"
            # on stderr and put nothing on stdout — a total, silent loss for
            # anything reading stdout, which is the whole chain. The other
            # early stop in this loop uses `break` and does reach the print;
            # two exits from one loop, and only one of them worked. #134.
            # **UNE MARCHE A TROIS FINS, ET CELLE-CI EN MANQUAIT UNE — #924.**
            # Mesure du 2026-09-28 : exit 6 sur 5 recherches sur 5 dont la page 1
            # n'etait pas pleine, et aucune des 11 a page pleine. Quand il n'y a pas
            # de page 2, ce site **renvoie la page 1** — la marche etait COMPLETE et
            # l'outil annoncait «partiel». *Un avertissement qui tire toujours ne vaut
            # pas mieux qu'un avertissement qui ne tire jamais, et il est plus dur a
            # retirer parce qu'il a l'air prudent.*
            if board_total is not None and len(rows) >= board_total:
                note(f"page {page} repeats page {page - 1}: **the results end "
                     f"there.** {len(rows)} emitted, board states "
                     f"{board_total} — complete. When there is no page {page}, "
                     f"this site serves page {page - 1} again; that is the end "
                     f"of the results and not a pagination failure.")
                ended = "complete"
                break
            if board_total is None and last_page < PAGE_FULL:
                note(f"page {page} repeats page {page - 1}, and page "
                     f"{page - 1} held {last_page} < {PAGE_FULL} — **the "
                     f"results end there.** The site's own total could not be "
                     f"read on this run, so this rests on the page being short "
                     f"rather than on a count: weaker, and said so.")
                ended = "complete-inferred"
                break
            note(f"page {page} repeats page {page - 1} entirely — the "
                 f"pagination did not advance. Stopping rather than looping; "
                 f"{len(rows)} row(s) so far and they are good, and they are "
                 f"on stdout below."
                 + (f" The board states {board_total}, so "
                    f"{board_total - len(rows)} are missing."
                    if board_total is not None else
                    " The board's own total could not be read, so how many "
                    "are missing is unknown."))
            partial = True
            ended = "stuck"
            break
        last_page = len(found)
        for p in found:
            row = card_init(a.site, p) if etat is not None else card(a.site, p)
            if not row["id"] or row["id"] in seen:
                repeats += 1
                continue
            seen.add(row["id"])
            rows.append(row)
        time.sleep(a.delay)
    if a.location:
        # Three values, not two — `(kept, dropped, labels)`. Unpacking two
        # raised `ValueError` on every `--location` run, after the sweep had
        # already been paid for.
        rows, dropped, labels = drop_report(rows, a.location)
        if dropped and not rows:
            # #2366: adverts were read, and the place asked for set every one aside
            note(kept_zero(dropped))
            witnessed = True
        if dropped:
            note(f"{dropped} row(s) dropped by the `{a.location}` filter, "
                 f"applied again here on the text the cards carry: "
                 f"{dict(sorted(labels.items(), key=lambda kv: -kv[1])[:5])}")
    for row in rows[:a.limit] if a.limit else rows:
        print(json.dumps(row, ensure_ascii=False))
    if not rows and not witnessed:
        note(zero_note(a.site, what=a.term, where=a.location))
    stated = sum(1 for r in rows if r["salary_stated"])
    located = sum(1 for r in rows if r["location_text"])
    # **Et le plafond atteint n'est pas une fin si le total est atteint.** Avec
    # `--pages 2` sur 36 annonces a 20 par page, la boucle epuise sa plage en ayant
    # TOUT lu : «stopped at the --pages ceiling» serait exact sur la cause et faux
    # sur le fait. Le temoin du site tranche ici aussi.
    if ended == "capped" and board_total is not None and len(rows) >= board_total:
        ended = "complete"
    # **Trois fins, nommees.** «over {a.pages} page(s)» disait le PLAFOND et non ce
    # qui a ete lu : une marche arretee en page 2 d'un plafond de 5 s'annoncait sur 5.
    fin = {"complete": "ended by itself — the board's total was reached",
           "complete-inferred": "ended by itself — inferred from a short page, "
                                "the board's total being unreadable",
           "stuck": "stopped: the pagination did not advance",
           "capped": f"stopped at the --pages ceiling of {a.pages}"}[ended]
    note(f"{len(rows)} ad(s) over {pages_read} page(s) read"
         + (f" of {a.pages} asked" if pages_read != a.pages else "")
         + f" — {fin}"
         + (f"; board states {board_total}" if board_total is not None else
            "; the board's own total was not readable")
         + ". "
         f"salary: {stated} of {len(rows)} carry a figure"
         + (" — **the JSON-LD block is present on all of them and empty on "
            "most** (#67)" if "json-ld" in sources else
            " — the state object carries `salary: null` where none is stated")
         + ". "
         f"location: {located} of {len(rows)}. "
         f"listing read from: {', '.join(sorted(sources)) or 'nothing'}"
         + (" (the JSON-LD fallback — the state object was not readable)"
            if sources == {"json-ld"} else "")
         + ". **The page classified this client "
         + (f"`{classe}`" if classe else "in no readable way")
         + "**: the board's total above is the one SERVED TO THIS CLIENT, not "
           "established as the board's (#1390: 127 against 240 in a browser "
           "classified `human`, one query, unexplained).")
    if repeats:
        note(f"{repeats} card(s) repeated across pages and were deduplicated — "
             f"paid placement, not a pagination failure: one ad was measured "
             f"at position 13 of page 1 and position 1 of page 2.")
    # **UNE LISTE PEUT ETRE SERVIE DEPUIS UN CACHE PLUS VIEUX QUE LE BALAYAGE
    # LUI-MEME, ET RIEN DANS LA SORTIE NE LE DISAIT — #1260.** Statut 200,
    # `exit 0`, « ended by itself — the board's total was reached », des annonces
    # bien formees : trois balayages quotidiens de suite sans une seule annonce
    # neuve, et le seul symptome etait une ABSENCE.
    #
    # Elle tire sur le SYMPTOME et pas sur la cause du jour : le jour ou ce n est
    # plus la variante d encodage, un corps vieux reste un corps vieux.
    #
    # **ET ELLE ENONCE L INSTRUMENT, JAMAIS LE VERDICT — refonte du 2026-11-04,
    # tranchee par un pair sur un specimen du CORPUS REEL et pas sur un modele.**
    # Sa premiere redaction disait « cette liste n est pas celle d aujourd hui »,
    # et c est FAUX des qu un terme n a rien publie de neuf : si rien n a paru
    # pendant N heures, un instantane de N heures EGALE le frais. **C est
    # ANALYTIQUE et non un releve, et la distinction a coute un specimen : le
    # 2026-11-04 cette clause citait `Agile Coach` — 160 offres identiques a l
    # origine — comme un cas MESURE, et il s est effondre.** Cette entree avait
    # ete peuplee par NOTRE propre requete dix minutes plus tot : elle egalait l
    # origine parce qu elle EN VENAIT. Deux mains mesuraient le meme hote dans la
    # meme fenetre de vingt minutes sans se dire QUELLES CLES elles touchaient, et
    # chacune lisait les ecritures de l autre comme du monde. La conduite qui
    # ferme ca n est pas de l attention : une main qui entre sur un hote annonce
    # ses cles, pas seulement sa presence. Une garde qui prononce « perime »
    # « perime » est la troisieme espece de garde defaillante — rouge sur du
    # correct — et elle se fera debrancher *parce qu elle a l air prudente*.
    #
    # Ce qui est vrai INCONDITIONNELLEMENT est « rien de publie depuis N heures
    # ne peut figurer dans cette sortie ». Ca ne peut pas etre un faux positif,
    # ca porte le nombre dont le lecteur a besoin, et ca n accuse pas l hote.
    # Meme famille que `traj_muette` et `_prov` dans `garde.sh` : des enonces sur
    # l INSTRUMENT, exemptes du silence precisement parce qu ils ne pretendent
    # pas trancher.
    _cache_age.clear()          # said here, page by page: the shared line would repeat it
    print(_cache_age.page_ages_line(site["host"], fraicheur), file=sys.stderr)   # #2686: kept in runs.jsonl
    lus = [(p, a) for p, a, _h in fraicheur if a is not None and a > 0]
    vieux = [(p, a) for p, a in lus if a > MAX_BODY_AGE]
    muets = [p for p, a, h in fraicheur if a is None and h]
    if muets:
        # On ne sait pas, et ne pas savoir n accuse pas plus que ca ne libere.
        note(f"page(s) {', '.join(map(str, muets))}: served from the edge's "
             f"cache and carrying no readable `Age` — **this run cannot "
             f"establish how old that body was.** Not counted as stale and not "
             f"counted as fresh; said, because the two read alike in a log.")
    if lus and not vieux:
        # **La ligne qui sort DES QU UN AGE EST LISIBLE, sous le seuil comprise,
        # et elle porte le cas que le CODE laisse passer EXPRES.** `Scrum Master`
        # a ete mesure servi depuis le cache a 11.5 h avec 11 offres quand l
        # origine en servait 12, dont une publiee huit heures plus tot : a cette
        # echelle c est un RETARD et non une PERTE — une annonce reste en ligne
        # des semaines, donc le balayage du lendemain la voit — alors qu un corps
        # qui ne bouge plus d un jour sur l autre ne la rendra jamais. Les deux
        # ne se distinguent pas DANS UN SEUL TOUR, donc le code ne tire qu au-dela
        # de l intervalle du balayage, et la ligne dit l age dans tous les cas.
        # *(specimen RAPPORTE par un pair, mesure sur deux clefs du meme terme.)*
        pv = max(lus, key=lambda pa: pa[1])
        note(f"cache age: page {pv[0]} came from the edge's cache with "
             f"`Age: {pv[1]}` s = {pv[1] / 3600.0:.1f} h. "
             f"{age_bound(fraicheur)} — a "
             f"statement about this reading, not about the board, which may "
             f"legitimately have published nothing in that window.")
    if vieux:
        pire = max(vieux, key=lambda pa: pa[1])
        note(f"**THIS READING IS BOUNDED, AND THE BOUND IS OLDER THAN THE "
             f"SWEEP ITSELF.** Page {pire[0]} came from the edge's cache with "
             f"`Age: {pire[1]}` s = {pire[1] / 3600.0:.1f} h, and "
             f"{len(vieux)} of {len(fraicheur)} page(s) read exceeded "
             f"{MAX_BODY_AGE / 3600.0:.0f} h. "
             f"{age_bound(fraicheur)}. So this run "
             f"is not a day's worth of reading whatever the counts above say — "
             f"the three ends, the totals and the board's own figure all "
             f"describe that body. Exit {EXIT_STALE} rather than 0. **It does "
             f"NOT say the rows are wrong:** a quiet term can be served old "
             f"and be identical to fresh, which is true BY CONSTRUCTION and "
             f"needs no specimen: if nothing was published for N hours, a "
             f"snapshot N hours old equals the fresh one."
             f"{fresh_route(a.site)}")
        print(_cache_age.fresh_route_line(a.site, FRESH_ROUTE.get(a.site)), file=sys.stderr)   # #2686
        # Deux codes ne peuvent pas sortir par la meme porte. Les deux FAITS se
        # disent sur stderr, et c est le plus fondamental qui prend le code : la
        # pagination d une lecture dont on vient d etablir qu elle est bornee
        # plus loin que l intervalle du balayage.
        sys.exit(EXIT_STALE)
    if partial:
        # **The status still says partial; only its timing changed.** Exit 6
        # after stdout has the rows, not instead of them.
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    global _TAG
    host = urllib.parse.urlsplit(a.url).netloc
    # **The second way in, and it had the same defect.** `ad` takes a URL
    # rather than `--site`, so nothing here ever set the tag: reading a
    # `www.jobs.ch` advertisement printed `[jobup]` over every line about it.
    for name, cfg in SITES.items():
        if cfg["host"] == host:
            _TAG = name
            break
    _refusal.stop(REFUSED, host)       # before the rules file is read
    v = robots_verdict(host)
    if not v["sweep"]:
        die(f"{host}: {v['reason']}", 8 if v["sweep"] is None else 7)
    status, body, landed, _entetes = get(a.url)
    # **Status, then where it landed, then the ad's own isActive — the block
    # count decides none of it.** jobup.md carries the four-state table (#88).
    if status == 410:
        die(f"{a.url}: HTTP 410 — the board says this ad is gone. It still "
            f"serves the ad's own text and its own JobPosting block, so a "
            f"check that counts blocks would call it open.", 3)
    if status == 404:
        die(f"{a.url}: HTTP 404 — this id never existed on this board. That is "
            f"a different fact from an ad that closed.", 3)
    if landed.rstrip("/") != a.url.rstrip("/"):
        die(f"{a.url} redirected to {landed}. **It is forbidden to conclude "
            f"'open' from a page reached by a redirect**: an expired ad lands "
            f"on its trade's category page, which carries ~20 valid "
            f"JobPosting blocks and no mention of the job (#88).", 3)
    found = postings(body)
    if not found:
        die(f"{a.url}: HTTP 200, no redirect, and no JobPosting. Read the page "
            f"before concluding anything — this is neither a served ad nor a "
            f"recognised absence.")
    p = found[0]
    row = card("jobup" if "jobup" in host else "jobs-ch", p)
    row["url"] = a.url
    desc = p.get("description") or ""
    row["description_chars"] = len(desc)
    if a.with_text:
        row["description"] = desc
    print(json.dumps(row, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="read the listing, one request per page")
    # `default=None`, not `default="jobup"`: argparse cannot otherwise tell
    # a chosen `jobup` from an unchosen one, and the announcement below has to.
    s.add_argument("--site", choices=sorted(SITES), default=None,
                   help=f"which of the two boards ({', '.join(sorted(SITES))})"
                        f"; defaults to {DEFAULT_SITE}, and says so when it "
                        f"does")
    s.add_argument("--term")
    s.add_argument("--location", help="town filter, accent-insensitive")
    s.add_argument("--pages", type=int, default=1)
    s.add_argument("--limit", type=int)
    s.add_argument("--delay", type=float, default=1.0)
    s.set_defaults(func=cmd_search)

    d = sub.add_parser("ad", help="one ad, with its open/closed state")
    d.add_argument("--url", required=True)
    d.add_argument("--with-text", action="store_true", dest="with_text")
    d.set_defaults(func=cmd_ad)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
