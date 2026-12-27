# Board adapter — Trampos (`trampos.co`, Brazil, #2915): a Brazilian board for creative, communication and technology jobs whose offers page is an Ember app with no offer address; `trampos.py` reads the offers of its declared sitemap, completed from the page — **off by default, refused in writing by the publisher**

<!-- verified: 2026-12-26 -->

<!-- hosts: trampos.co -->
<!-- script: trampos.py -->
<!-- countries: BR -->
<!-- terms-read: forbids-automation · https://trampos.co/legal/termos-uso-condicoes-legais · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:02:27Z, 95 B, md5 6ea61d20581e): `*` refuses only `/admin/`; `Sitemap: https://trampos.co/sitemaps/sitemap.xml.gz`. `/oportunidades` (2026-12-26 03:06:44Z, 76 872 B, md5 f8a457f3678c): `window.initialLoad` config holds 27 `highlighted_opportunities` and 13 «mais recentes!», 39 distinct, **no offer address**. The bundle that builds the addresses is on `cdn0.trampos.co`, whose `robots.txt` is `Disallow: /` for everyone — never asked for (refused by our tool, 2026-12-26). `sitemaps/sitemap.xml.gz` (2026-12-26 04:08:00Z, 95 473 B gzip, md5 66f9b4851eda; 939 120 B XML): 6 073 entries, **147** `/oportunidades/<id>-<slug>`, all 39 of the page among them; the other entries are company and profile pages at the root. **No adapter run** · 2026-12-26 -->
<!-- witness: the 39 offers of the page, all found among the sitemap's 147 by id · 2026-12-26 -->
<!-- terms: forbids-automation · § 2.5 · 2026-12-25 -->

## Refused in writing by the publisher

The «Condições Gerais de Uso», § 2.5, list what a candidate may not do:

> «cópias mediante tecnologias de buscador tipo "Robot/Crawler" não é necessário para a correta
> utilização dos serviços do site, pelo que está expressamente proibido»

In English: copies made by search technologies of the "Robot/Crawler" type are not needed to use
the site's services properly, and are therefore expressly forbidden; the same list forbids a candidate to use mechanisms, software or scripts in relation to the use of the site.

<https://trampos.co/legal/termos-uso-condicoes-legais>, read 2026-12-25. No AI clause was
found. No directive of `robots.txt` repeats the refusal. The board is **off by default**: the
adapter sends nothing, not even for `robots.txt`, until the user writes
`boards.trampos.terms_acknowledged: true` in their own `config.yml` (#2273). Built under the
owner's Q56 (2026-12-14) and the pilot's ruling of 2026-12-26 (one read of the declared sitemap,
CVs filtered, no address composed).

## What the script reads

`/oportunidades`, then the sitemap: two requests, paced at 2 s.

- **One record per offer address in the sitemap.** Only `/oportunidades/<id>-<slug>` entries
  are read; company and profile pages are never emitted.
- **Where the page carries the same id**, the record takes its title, company, place (or «home
  office»), type, category and `posted`. That was 39 of 147 on 2026-12-26.
- **Elsewhere** the title is the slug in words (`title_from_address: true`) and nothing else is
  known. `lastmod` is carried as `changed`.
- An offer of the page that the sitemap does not list has no address. It is counted and not
  emitted.
- An e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** an offers page that fails or carries no `initialLoad`; the titles
  then all come from the addresses. A sitemap that fails is broken; one with no offer address
  is a misreading.
