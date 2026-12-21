# Board adapter — ClasificadosPR (`clasificadospr.com`, Puerto Rico): the classified ads of GFR Media (El Nuevo Día), jobs section — **«99 resultados» on 2026-12-21, all 99 read in a tab over the 5 pages the page links**; the pager exists only in the browser: `route: browser` (#2636)

<!-- verified: 2026-12-21 -->

<!-- hosts: clasificadospr.com, www.clasificadospr.com -->
<!-- script: none -->
<!-- countries: PR -->
<!-- terms-read: personal-use · https://www.clasificadospr.com/pages/terminos-y-condiciones · 2026-12-21 -->
<!-- content: measured · **a tab, 2026-12-21 02:32:01–02:32:25Z, no visible challenge: `/listings/empleos` («24 de 99 resultados») and the four pages its pager links (`?page=2` … `?page=5`, page 5 linking no «>»): 24 + 24 + 24 + 24 + 3 = 99 cards, 99 distinct, «99 de 99 resultados» on the last** · 2026-12-21 -->
<!-- witness: the list's own «N de 99 resultados», read in the tab on each page · 2026-12-21 -->
<!-- route: browser · 99 · 2026-12-21 -->

**What it is:** ClasificadosPR, the classified ads of GFR Media, the publisher of El Nuevo Día. Its jobs section is
`/listings/empleos`, with the subsections `empleos-generales`, `-temporeros` and `-ventas`. Most adverts are short
notices from small employers in Puerto Rico, with a town and a contract type. Found by the national pass on Puerto Rico
(2026-12-21). Issue #2636. A different site from `clasificadosonline.md`.

## Rules and terms

- **Rules** (`robots.txt`, 02:28:46Z, 200, 769 B): **no group at all**, only twelve `Sitemap:` lines. Nothing is refused.
- **Terms** (`/pages/terminos-y-condiciones`, linked from `/`, read 02:29:07Z): GFR Media offers its content «para su uso
  personal, y no comercial», and § 6.2 limits use to «propósitos estrictamente personales, no comerciales». **No clause
  names robots, spiders, scraping or automatic means**, and no sum is set: **`personal-use`**. A user reading the list
  for their own job search is that use. Nothing is republished, and no advert's text is kept.

## Why the browser

- **HTTP gives one page of five.** `fetch-body.py` on `/listings/empleos` (02:29:18Z on `www.`, 02:31:26Z on the bare
  host: the same 160 294 B, md5 6d112d48b476) states «24 de 99 resultados» and carries 24 cards and **no pager**: 0
  `page-link` and no `?page=` address.
- **In a tab the page writes its own pager**: `<a class="page-link" href="/listings/empleos?page=2">`, «>» to the next
  page and «>>» to the last. Each page links the next one until the last, which links no «>».
- **The sitemaps are a dead end** (route (b), tried first): `dynamic_paths.xml.gz` answered **HTTP 500** (02:31:14Z), and
  `sitemap.xml.gz` lists 13 static pages and no advert (02:31:18Z).
- **So no address is composed** (pilot's decision, 2026-12-21, (c)). Composing `?page=N` over HTTP with the bound taken
  from «99 resultados» was refused: a bound read from a counter is a composed one.

## The route, in a tab

1. Open `/listings/empleos`. If the tab shows a challenge, stop and click nothing (Q40). On 2026-12-21 at 02:31Z and
   02:32Z there was none.
2. Read the cards (`a[href^="/listings/empleos-"]`, one advert each, id = the address's last segment) and the page's
   «N de M resultados».
3. Follow the «>» link the page writes, and stop on the page that has none. The walk ends when the last page's «N»
   equals «M».

Each card gives a title, a contract type («Tipo de empleo») and a town («Puerto Rico >> San Juan»). The cards carry a
«Llamar» button, which is never followed. **Some addresses and titles hold the poster's phone number** (three movers'
ads on 2026-12-21). The record keeps the address, and the phone number is never copied out of it.
