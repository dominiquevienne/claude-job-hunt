# Board adapter — Talenteca (`www.talenteca.com`, Mexico, #2923): a national job board whose list page carries its newest offers as an embedded search payload; `talenteca.py` reads them — **off by default, refused in writing by the publisher, AI named in the clause**

<!-- verified: 2026-12-26 -->

<!-- hosts: www.talenteca.com -->
<!-- script: talenteca.py -->
<!-- countries: MX -->
<!-- terms-read: forbids-automation · https://www.talenteca.com/terminos-y-condiciones · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:11:44Z, 621 B, md5 bdd168779ac1): `*` refuses `/postular`, `/acceder`, `/cerrar-sesion*`, `/admin-console`, `/api/v1/xml-feeds/*` and the blog's login; `/empleos` permitted with `certain: True`, no `Crawl-delay`. `/empleos` (2026-12-26 03:07:44Z, 171 939 B, md5 d3be0fe8080e): the embedded payload states `total` 7 749 and `total_pages` 369 and holds 20 results, all `mx`, all active, none from a test account. The only list page fetched (Q56); **no adapter run** · 2026-12-26 -->
<!-- witness: the payload's own `total` (7 749) printed beside the 20 offers read — a declared sample, not a match · 2026-12-26 -->
<!-- terms: forbids-automation · § A.6 · 2026-12-25 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms, § A.6, and names AI agents in the same
sentence (the text is in the page's script):

> «no usar ningún sistema automatizado ni manual (bots, scrapers, arañas, IA, Agentic AI, etc),
> de manera directa o indirecta, para acceder, extraer datos o enviar contenido al Servicio»

In English: not to use any automated or manual system (bots, scrapers, spiders, AI, agentic AI,
etc.), directly or indirectly, to access, extract data from or send content to the Service;
the clause names AI and agentic AI by name, and the next sentence forbids using the Site to
develop, train, tune or improve any third-party machine-learning model or AI system.

<https://www.talenteca.com/terminos-y-condiciones>, read 2026-12-25. No directive of
`robots.txt` repeats it. The board is **off by default**: the adapter sends nothing, not even for
`robots.txt`, until the user writes `boards.talenteca.terms_acknowledged: true` in their own
`config.yml` (#2273); the warning says the clause names AI (Q48/Q51). Built on one reading of the
list, under the owner's Q56 (2026-12-14).

## What the script reads

`/empleos`, once. It reads the newest 20 offers that the page embeds, a **declared sample** set
against the stated total. The Elm app builds its own pager, and the adapter composes none.

- **Each offer becomes one record:** title, company (`employer`), city and state, category,
  industry, monthly salary in MXN when given, `posted` from `published_at`, and the address
  `/anuncio?j_id=<id>` (the id is the ledger key).
- **Not emitted, and counted:** an inactive offer, or one from a test account.
- No description is carried. An e-mail address or a telephone number in a title is withheld and
  declared.
- **Partial runs (exit 6):** an offer with no id, title or address on the host, or an empty list
  against a stated total. A page with no payload is a misreading.
