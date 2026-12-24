# Board adapter — Tribuna de La Habana (`www.tribuna.cu`, Cuba): the Havana newspaper's «Empleo» offers — **its policy forbids automated access in writing, so it is OFF by default**; `tribuna_habana.py`, written from one reading of its section on 2026-12-22 (4 offers, undated) (#2755)

<!-- verified: 2026-12-22 -->

<!-- hosts: www.tribuna.cu -->
<!-- script: tribuna_habana.py -->
<!-- countries: CU -->
<!-- terms-read: forbids-automation · https://www.tribuna.cu/politica-privacidad/ · 2026-12-22 -->
<!-- terms: forbids-automation · privacy policy, «Uso»: automated means, scripts, web crawlers · 2026-12-22 -->
<!-- content: measured · **one reading, 2026-12-22 (Q56: to write an adapter shipped off): `/tipo-de-oferta/empleo/` 18:03:43Z, 200 under Claude-User through `bin/fetch-body.py`, parsed by `tribuna_habana.py`'s own functions offline — 4 offers (RadioCuba, the Centro de Información para la Prensa twice, a driving school), no date on the list, no pager, no count.** Not a live run of the adapter: it does not run until the user answers · 2026-12-22 -->
<!-- witness: none — the section states no total and has no pager; its 4 offers were counted on the one page · 2026-12-22 -->
<!-- route: http · 4 · 2026-12-22 -->

**What it is:** *Tribuna de La Habana*, Havana's provincial newspaper. Its section «Empleo» (`/tipo-de-oferta/empleo/`,
linked from `/`) carries vacancy posts, mostly from state employers. Found on 2026-12-22 by a web search during the
coverage pass on Cuba. Issue #2755.

## Refused in writing by the publisher

The site links no terms of use. Its privacy policy has a heading «Uso», and under it:

> «Se compromete a no acceder, o intentar acceder, a ninguno de los servicios utilizando medios automatizados, incluidos secuencias de comandos o rastreadores web»

https://www.tribuna.cu/politica-privacidad/, read 2026-12-22

In English: the user undertakes not to access, or try to access, any of the services by automated means, scripts or web
crawlers included. No sum of money, nothing about AI. `robots.txt` disallows nothing, but it allows no AI in words, so
the policy decides.

**So the board is off by default** (the owner's rule of 2026-12-10/11, `shared/setup.md` §5j, #2273, #2350), named in the
grouped warning. `tribuna_habana.py` sends nothing, not even for `robots.txt`, until the user writes
`boards.tribuna-habana.terms_acknowledged: true` in their own `config.yml`. The host is on the pause list since
2026-12-22.

**An order kept wrong on 2026-12-22:** the policy and the section page were fetched in one command, so the section was
requested before the clause had been read (the rule says terms first). The section page is the only page of listings
ever read, and it is the reading this adapter was written from.

## The rules and the name we send

`robots.txt` (18:03:13Z, 200, 172 B, md5 `db1c38d5613c`) is Yoast's block: `*` disallows nothing, one sitemap. No
`Crawl-delay`; our `Pace` keeps 2 s. Claude-User.

## The route

The section page shows each offer as an `h5` title followed by a «Más información» link to `/oferta/<slug>/`. The page
opens with an `h5` that never closes before the first offer's; the reader stops a title at any `h5` tag.

- **There is no date on the list.** Each record says `posted: null`, and the run counts them as undated. The offer
  pages are not read.
- No pager and no count: the witness is the one page.
- An untitled offer or a failed page makes the run partial (exit 6). A page with no offer is INDETERMINATE (exit 6).
- The request leaves for the section page only: no offer page, no feed.
