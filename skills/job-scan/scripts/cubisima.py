#!/usr/bin/env python3
"""Cubisima Empleos (`www.cubisima.com`) — Cuba's first adapter.

  cubisima.py places
  cubisima.py list --place la_habana [--limit 20]
  cubisima.py list --place la_habana --fetch --since 2026-09-01 [--limit 50]
  cubisima.py ad --url https://www.cubisima.com/empleos/oferta/<slug>-<id>

**The listing is read page by page, to the total the page states (#1646).**
Until 2026-12 one request returned every id: the page wrote the whole result
set into `localStorage.setItem('searchAnuncios', …)` (6 068 ids for La Habana
on 2026-09-07). **On 2026-12-07 that array was gone** from two places measured
three minutes apart. The page now renders thirty `<li class="c26-emp-card"
id="<guid>">` cards, states its total in its `<title>` («… – 779 ofertas |
…») and links a pager `?page=N` (26 pages for 779). So the ids cost one
request per thirty, and the fields one request each; those are different
prices and this module keeps them apart. A sweep that stops before the total
says how many it read against how many the page states.

NOTHING HERE IS A GUESSED URL

Cuba's page recorded three open hosts, no declared sitemap and no measurement.
There is still no sitemap. **Every path this module uses is written down by
the site itself:**

    /empleos                         linked from the home page
    /empleos/por-provincias          linked from /empleos
    /empleos/ofertas/-/<place>       linked from /empleos/por-provincias
    /empleos/oferta/<slug>-<id>      the link of each card

**The `-` in the listing path is the site's own wildcard for «any
category»**, taken from its own links and not invented. *`portaljob-madagascar`
is the counter-case measured the same day: there the route was not declared
anywhere, and guessing one would have been a probe.*

THE ADVERT IS READ ON ITS OWN PAGE, NEVER ON THE API (#2265)

Until 2026-12 `ad` and `list --fetch` called `/empleos/empleo-api/<id>!<type>`. The site's rules now
write `Disallow: /empleos/empleo-api/` for everyone (read 2026-12-10), so this module no longer
builds that address. The advert's ordinary page is open and carries one `JobPosting`: title,
employer, place, contract, text, date published and closing date.

THE CONTACT DETAILS NEVER LEAVE

The page prints the poster's name, telephone, WhatsApp and e-mail. None is emitted, by `ad` or by a
sweep; `withheld_fields` names what the page carried, and the address of the advert is in every row.

WHAT THE LISTING CARD CARRIES WITHOUT ANY FURTHER REQUEST

    title · employer · municipality, province · relative date («Hoy») · views

*The relative date is why `--since` requires `--fetch`*: «Hoy» and «Ayer»
cannot be compared to a date, and turning them into one at read time would
bake this run's clock into the row. `datePosted` on the advert's page is a real date.

Verified against the live site on 2026-09-07.
"""

import _console  # noqa: F401  (patches argparse's writer -- see #1166)
import argparse
import html as html_mod
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

import _withheld
from _decode import decode_body
from _open import Open, add_max_age, today_utc
from _withheld import taken, withheld_a_contact
from _pace import Pace
from _robots import allowed as robots_allowed, full_path, wire_url
from _ua import UA
import _gated  # #1607: redirects follow only where the rules allow the target

BASE = "https://www.cubisima.com"
PROVINCES = BASE + "/empleos/por-provincias"

EXIT_BROKEN, EXIT_GONE, EXIT_PARTIAL = 2, 3, 6
EXIT_REFUSED, EXIT_UNKNOWN = 7, 8

# #1646, measured 2026-12-07: one card per advertisement, its guid in `id`.
CARD = re.compile(r'<li class="c26-emp-card"[^>]*\bid="([^"]+)"[^>]*>(.*?)</li>', re.S)
HREF = re.compile(r'<a class="c26-emp-card-link"[^>]*\bhref="(/empleos/oferta/[^"#?]+)"')
TITLE = re.compile(r'<strong class="c26-emp-card-title"[^>]*>(.*?)</strong>', re.S)
WHEN = re.compile(r'<span class="c26-emp-card-when"[^>]*>(.*?)</span>\s*(?:<span class="c26-emp-badge|</span>)', re.S)
LINE = re.compile(r'<span class="c26-emp-card-line"[^>]*>\s*<svg\b.*?<path d="([^"]*)".*?</svg>(.*?)</span>', re.S)
# the icon says what a line is: the building is the employer, the pin the place
BUILDING, PIN = "M4 21V5", "M12 21s"
# «Empleos en La Habana (Cuba) – 779 ofertas | Cubisima»: the total the page states
TOTAL = re.compile(r"<title>[^<]*?(\d[\d.,]*)\s+ofertas\b", re.S)
PER_PAGE = 30
PLACE_LINK = re.compile(r'/empleos/ofertas/-/([^"\']+)["\']')

LD = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S)
AD_URL = re.compile(r"https://www\.cubisima\.com/empleos/oferta/[\w%.\-]*?(\d+)")
MAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = _withheld.phone(r"\+?\d[\d\s().\-]{6,}\d", not_after="$", seven=True)
# What the page's contact block prints, as a witness CLASS (#1321). Read for its presence, never for its value.
# The block alone: the site's own footer and share links carry the same marks on every page.
BLOCK = re.compile(r'<ul class="c26-emp-clist">.*?</ul>(?:\s*<div class="c26-emp-contact-btns">.*?</div>)?', re.S)
CONTACT = (("poster:name", re.compile(r"<li>(?:\s*<svg\b.*?</svg>)?\s*<span>[^<]+</span>", re.S)), ("poster:telephone", re.compile(r'href="tel:')),
           ("poster:messaging", re.compile(r"wa\.me/\+?\d")), ("poster:e-mail", re.compile(r"__cf_email__|mailto:")))


# #1398 T5 / #1646: what a `list` run must produce to count as working — measured LIVE on
# 2026-12-07 21:34:50–21:35:30Z (`list --place Cualquier_municipio_%28La_Habana%29`):
# title, url, ledger_id filled on every one of the 779 records, 779 read against 779 stated.
RUN_CONTRACT = {"fields": ("title", "url", "ledger_id"), "sweep": ("list",)}


def die(msg, code=EXIT_BROKEN):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg):
    print(f"[cubisima] {msg}", file=sys.stderr)


def gate(url):
    parts = urllib.parse.urlsplit(url)
    a = robots_allowed(parts.netloc, full_path(parts))
    if a["allowed"] is None:
        die(f"{url}: {a['reason']}", EXIT_UNKNOWN)
    if not a["allowed"]:
        die(f"{url}: {a['reason']}", EXIT_REFUSED)
    return a


# The host declares no `Crawl-delay`; this spacing is ours and declared as ours.
_PACE = Pace("www.cubisima.com", own=1.5)


def get(url):
    gate(url)
    _PACE.wait()
    req = urllib.request.Request(wire_url(url), headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "es-CU,es;q=0.9,en;q=0.8",
    })
    try:
        with _gated.urlopen(req, timeout=60) as r:
            return r.getcode(), decode_body(r.read(), r.headers)[0]
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        die(f"{url}: {type(e).__name__}: {e}")


def clean(s):
    return " ".join(html_mod.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())


def fold(s):
    n = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in n if not unicodedata.combining(c))


def cmd_places(a):
    places = places_declared()
    if not places:
        die(f"{PROVINCES} declared no place link in {len(page)} characters — "
            f"read the bytes before believing the zero.")
    note(f"{len(places)} place(s) declared by the site. **These are its own "
         f"links**, not a list this module keeps.")
    print(json.dumps({"source": "cubisima", "country": "CU",
                      "places": places}, ensure_ascii=False, indent=1))


def places_declared():
    """The place slugs the site links on its own provinces page."""
    code, page = get(PROVINCES)
    if code != 200:
        die(f"{PROVINCES}: HTTP {code}")
    return list(dict.fromkeys(PLACE_LINK.findall(page)))


def listing(place, limit=None):
    # **An unknown place is not an empty result — it is the whole country.**
    # `--place zzz_pas_un_lieu` returned 9 486 advertisements, the unfiltered
    # national set, with `"place": "zzz_pas_un_lieu"` printed beside it. *A
    # typo would have produced a number that is real, large, plausible and
    # about the wrong thing*, and nothing in the output would have said so.
    # So the slug is checked against the site's own list before use, at the
    # cost of one request.
    known = places_declared()
    if place not in known:
        near = [k for k in known if fold(place)[:6] in fold(k)][:5]
        die(f"`{place}` is not one of the {len(known)} places this site "
            f"links. **An unknown place does not return nothing here: it "
            f"returns the whole country** — 9 486 advertisements on "
            f"2026-09-07 — under the name you typed. "
            + (f"Closest declared: {', '.join(near)}." if near else
               "Run `places` for the list."))
    url = f"{BASE}/empleos/ofertas/-/{place}"
    ids, cards, total, pages = [], {}, None, 0
    page_no = 1
    while True:
        page_url = url if page_no == 1 else f"{url}?page={page_no}"
        code, page = get(page_url)
        if code != 200:
            die(f"{page_url}: HTTP {code}")
        pages += 1
        found = cards_of(page)
        if page_no == 1:
            m = TOTAL.search(page)
            total = int(re.sub(r"[.,]", "", m.group(1))) if m else None
            if not found or total is None:
                die(f"{url}: {len(found)} `c26-emp-card` card(s) and "
                    f"{'no' if total is None else 'a'} stated total in "
                    f"{len(page)} characters. **This is NOT an empty place**: "
                    f"the page this module reads carries both, and it found "
                    f"{'neither' if not found and total is None else 'only one'}"
                    f" — read the bytes before believing a zero.")
        new = [g for g in found if g not in cards]
        for g in new:
            ids.append(g)
            cards[g] = found[g]
        if not new or len(ids) >= total or (limit and len(ids) >= limit):
            break
        page_no += 1
    return url, ids, cards, total, pages


def cards_of(page):
    """`{guid: card fields}` for the cards one listing page renders, in page order."""
    out = {}
    for guid, block in CARD.findall(page):
        t, d, h = TITLE.search(block), WHEN.search(block), HREF.search(block)
        lines = {icon[:7]: clean(text) for icon, text in LINE.findall(block)}
        when = re.split(r"<svg\b.*?</svg>", d.group(1), flags=re.S) if d else []
        out[guid] = {
            "title": clean(t.group(1)) if t else None,
            "url": BASE + h.group(1) if h else None,
            "employer": lines.get(BUILDING) or None,
            "where": lines.get(PIN) or None,
            # **Relative, and named so.** «Hoy» is not a date and must not be
            # turned into one at read time.
            "posted_relative": clean(when[1]).rstrip(" ·") or None if len(when) > 1 else None,
        }
    return out


def scrub(s):
    s = MAIL_RE.sub("[e-mail withheld]", s or "")
    return PHONE_RE.sub("[telephone withheld]", s).strip() or None


def text(markup):
    return "\n".join(x for x in (clean(l) for l in re.split(r"<br\s*/?>|</(?:p|li|ul|div)>", html_mod.unescape(markup or ""))) if x)


def posting(url):
    """(the page's `JobPosting`, the contact classes it prints), or (None, why)."""
    code, page = get(url)
    if code in (404, 410):
        return None, f"gone — HTTP {code}"
    if code != 200:
        return None, f"HTTP {code}"
    for block in LD.findall(page):
        try:
            d = json.loads(block, strict=False)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            block = "".join(BLOCK.findall(page))
            return d, [name for name, rx in CONTACT if rx.search(block)]
    return None, "no JobPosting on the page"


def row(guid, url, d, held):
    place = d.get("jobLocation") if isinstance(d.get("jobLocation"), dict) else {}
    where = place.get("address") if isinstance(place.get("address"), dict) else {}
    org = d.get("hiringOrganization") if isinstance(d.get("hiringOrganization"), dict) else {}
    out = {"source": "cubisima", "id": guid,
           "ledger_id": f"cubisima:{guid}", "countries": ["CU"], "url": url,
           "title": scrub(clean(d.get("title"))), "employer": scrub(clean(org.get("name"))),
           "category": clean(d.get("industry")) or None,
           "province": clean(where.get("addressRegion")) or None, "municipality": clean(where.get("addressLocality")) or None,
           "contract": clean(d.get("employmentType")) or None, "remote": d.get("jobLocationType") == "TELECOMMUTE",
           "posted": (d.get("datePosted") or "")[:10] or None, "closes": (d.get("validThrough") or "")[:10] or None,
           "details": scrub(text(d.get("description")))}
    names = sorted(set(held) | set(taken(out)))
    out["withheld_fields"] = names or None
    if withheld_a_contact(names):
        out["contacts_withheld"] = True
    return out


def cmd_list(a):
    url, ids, cards, total, pages = listing(a.place, a.limit)
    note(f"{len(ids)} advertisement id(s) for `{a.place}` read over {pages} "
         f"page(s), against {total} the page states"
         + (" (complete)" if len(ids) >= total else
            f" — **{total - len(ids)} not read**"
            + (f", the sweep stopped at --limit {a.limit}" if a.limit and len(ids) >= a.limit
               else ", the pager ended first")) + ".")
    if a.since and not a.fetch:
        die("`--since` needs `--fetch`. The card carries a relative date "
            "(«Hoy», «Ayer»), and turning that into a date at read time would "
            "bake this run's clock into the row. The date on the "
            "advertisement's page is a real one.")
    if not a.fetch:
        rows = [dict({"source": "cubisima", "id": g,
                      "ledger_id": f"cubisima:{g}", "countries": ["CU"]},
                     **cards.get(g, {"on_this_page": False}))
                for g in ids]
        if a.limit:
            rows = rows[: a.limit]
        print(json.dumps({"source": "cubisima", "country": "CU",
                          "place": a.place, "advertisements": total,
                          "ids_read": len(ids), "pages_read": pages,
                          "returned": len(rows),
                          "ads": rows}, ensure_ascii=False, indent=1))
        return
    todo = ids[: a.limit] if a.limit else ids
    note(f"reading the page of {len(todo)} advertisement(s) of {len(ids)} at "
         f"{_PACE.source()}. **Contact details are withheld.**")
    kept, broken, dropped, opened = [], [], 0, Open(today_utc(), a.max_age)
    for guid in todo:
        url = cards[guid]["url"]
        d, held = posting(url) if url else (None, "its card carries no link")
        if d is None:
            broken.append((guid, held))
            continue
        r = row(guid, url, d, held)
        if not opened.keep(r["closes"], r["posted"]):
            continue
        if a.since and (not r["posted"] or r["posted"] < a.since):
            dropped += 1
            continue
        if a.search and fold(a.search) not in fold(r["title"] or ""):
            continue
        kept.append(r)
    read = len(todo) - len(broken)
    note((f"0 open today among the {read} read" if read and not opened.kept else f"{len(kept)} kept of {read} read") + f"; {opened.said()}")
    if broken:
        note(f"{len(broken)} unreadable: "
             + "; ".join(f"{g} ({w})" for g, w in broken[:5]))
    print(json.dumps({"source": "cubisima", "country": "CU", "place": a.place,
                      "advertisements": total, "read": len(todo),
                      "kept": len(kept), "unreadable": len(broken),
                      "filtered_out": dropped, "ads": kept},
                     ensure_ascii=False, indent=1))
    if broken and not kept:
        sys.exit(EXIT_BROKEN)
    if broken:
        sys.exit(EXIT_PARTIAL)


def cmd_ad(a):
    m = AD_URL.fullmatch(a.url)
    if not m:
        die(f"{a.url}: not an advertisement's address (https://www.cubisima.com/empleos/oferta/<slug>-<id>)")
    d, held = posting(a.url)
    if d is None:
        die(f"{a.url}: {held}",
            EXIT_GONE if held.startswith("gone") else EXIT_BROKEN)
    # the page names the number, the list adds the type («40383!1»): without the list the type is unknown
    print(json.dumps(row(m.group(1), a.url, d, held), ensure_ascii=False, indent=1))


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    pl = sub.add_parser("places", help="the places the site itself links")
    pl.set_defaults(func=cmd_places)

    li = sub.add_parser("list", help="every advertisement id for one place")
    li.add_argument("--place", required=True,
                    help="a slug from `places`, e.g. `la_habana`")
    li.add_argument("--fetch", action="store_true",
                    help="read each advertisement's own page. **Contact "
                         "details are withheld**")
    li.add_argument("--since", metavar="YYYY-MM-DD",
                    help="the advertisement's own date. Requires --fetch: "
                         "the card's date is relative")
    li.add_argument("--search", help="match the title; folds accents")
    li.add_argument("--limit", type=int)
    add_max_age(li)
    li.set_defaults(func=cmd_list)

    ad = sub.add_parser("ad", help="one advertisement, from its own page")
    ad.add_argument("--url", required=True, help="the `url` a `list` row gives")
    ad.set_defaults(func=cmd_ad)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
