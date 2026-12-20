# Board adapter — Educarriere (`emploi.educarriere.ci`, Côte d'Ivoire): an Ivorian job and training board — **26 adverts emitted, the ones its front page writes, of the 906 stated**; adapter `educarriere.py` (#2609)

<!-- verified: 2026-12-20 -->

<!-- hosts: emploi.educarriere.ci -->
<!-- script: educarriere.py -->
<!-- countries: CI -->
<!-- terms-read: none-found · https://emploi.educarriere.ci/ · 2026-12-20 -->
<!-- content: measured · **`educarriere.py list`, 2026-12-20 16:22:39–16:23:24Z, exit 0, under Claude-User — 26 emitted from the 26 adverts `/` writes, of the 906 stated; 0 past their closing date, 0 unreadable.** Posted 2026-07-17 to 2026-12-18, closing 2026-12-24 to 2027-01-31 · 2026-12-20 -->
<!-- witness: `id="ec-hero-count"` (906) on `/`, against the adverts it writes · 2026-12-20 -->
<!-- route: http · 26 · 2026-12-20 -->

**What it is:** Educarriere publishes jobs, internships, training and news in Côte d'Ivoire. A search named it on
2026-12-20, while the Côte d'Ivoire had six adapters. Issue #2609.

## The rules, the terms and the name we send

`robots.txt` returns **HTTP 404** (2026-12-20 16:20:35Z), so there are certainly no rules. The request goes out under
**Claude-User**.

**Terms:** the only «conditions d'utilisation» link is `href="#"`, in the sign-up form («J'accepte les conditions
d'utilisation»). No terms text is published on `/` or anywhere it links. So: `none-found`.

## The route, and why it stops at the front page

`/` states the count («906 offres en ligne», `id="ec-hero-count"`) and writes the latest adverts (`/offre-<n>-<slug>.html`,
26 on 2026-12-20). The other routes it writes give no more:
- **«Toutes les Offres»** (`/emploi/page/all`, 16:21:20Z): 82 bytes of script that send the browser to `/index.php/`, with
  no list.
- **`/emploi-accueil`** (16:21:34Z): the same 26 adverts, with no pager written.

So a run reads the adverts `/` writes and says «26 of the 906 stated». No address is composed.

**The page's XHR is a counter, not a list** (pilote's order, 2026-12-20). It was observed in a tab at 16:31Z, with no
challenge shown: clicking the «Informatique» chip sent `GET /index.php/views/emploi_offres_ajax.php?typeemploi1=INFO&niveau1=&typeoffre=&anciennete=&codes=&mots_cles=`.
It carries no key and no token. The page's script (`fetchCount`) reads only `<nboffres>N</nboffres>` from the reply, to
update the hero's figure. Replayed once by our client (16:31:59Z, Claude-User, no cookie), the same address returned the
front page itself (332 591 B, the same 26 adverts, no `<nboffres>`). `robots.txt` was still 404 (16:31:11Z, same md5). So no
route reaches the 906: the full search goes through the `formoffres` form, which is not submitted.

**The record:** each advert page carries a JSON-LD `JobPosting`. The record takes `identifier.value` (the id), `title`,
`hiringOrganization.name`, `jobLocation`, `industry`, `employmentType` (deduplicated, since the board repeats it),
`datePosted` and `validThrough`, plus the advert's address. The description is never read into it: it carries the
recruiters' contacts. An advert past its `validThrough` is set aside and counted. An advert with no readable JobPosting
makes the run partial. `--limit N` stops reading once N records are emitted.
