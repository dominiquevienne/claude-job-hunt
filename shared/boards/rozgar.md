# Board adapter — Rozgar (Pakistan)

<!-- verified: 2026-09-14 -->

<!-- hosts: www.rozgar.pk -->
<!-- script: none -->
<!-- countries: PK -->
<!-- content: indeterminate · the sitemap holds 3 URLs, frozen since 2020, and the 327 kB homepage carries 0 `JobPosting` — no enumerable surface was found on 2 paths · 2026-09-05 -->
<!-- witness: none found — nothing on the site states a total, and the sitemap counts pages rather than advertisements -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire (14.09) — validé par le propriétaire le 14.09.2026 (verbatim : « 1, 2, 3, 4, 5 => exclue ») — measured: a mobile application with a web landing page — no list, no count, no advertisement reachable from the web (2026-09-14) · 2026-09-14 -->
<!-- hosts-source: third brand of the house that operates `rozee.pk`, itself found through `mihnati.com`'s declaration · 2026-09-05 -->

**Not disqualified. Not qualifiable.** The distinction matters and this card
exists to hold it: a board that refuses us, one that has closed, and one we
cannot count are three different facts, and the third is the easiest to write
as one of the other two.

## The site is in production and nothing enumerates it

```
sitemap          3 URLs, most recent lastmod in 2020
homepage         327 kB, 0 `JobPosting`
```

**Six years without a sitemap update, on a site that serves.** So the sitemap
is not a stale copy of the board — it never described it. And the homepage is
large and carries no structured posting, so the ads it shows are not machine
readable at the two entry points a reader would try.

**`content: indeterminate`, with the figure and the paths.** Not `measured`,
because nothing was counted; not `out-of-domain`, because it *is* a job board;
not `assumed`, because two paths were actually looked at. *A count refused is
worth more than a count reduced* — the module written for that trap says the
same thing about `<loc>` counts.

## The product is not the one the family's other brands sell

Blue-collar recruitment, where `rozee.pk` is white-collar. **That is a reason
to keep the card rather than fold it into `rozee.md`**: a second brand with a
different market is not a mirror, and if it ever publishes a feed it will
publish a different population.

## The house

`mihnati.com` · `rozee.pk` · **`rozgar.pk`** · `rozeegpt.ai` · `recruit-ai.co`

Found by following `mihnati.com`'s own `robots.txt`, which declares
`rozee.pk`'s sitemap index. See `rozee.md` and issue #163.

## What would reopen this

A feed, a sitemap that moves, or a listing page carrying `JobPosting`. **Any of
the three turns `indeterminate` into a number.** Until then this card records
that the question was asked and on which paths — which is the whole difference
between an unread board and an unexamined one.

## Re-measured 2026-09-08 — the listing endpoint answers 200 with an error

**Guard re-taken and it opens.** `robots.txt` disallows only `/beta/` and
`/demo/` and declares the sitemap; nothing here refuses us.

```
/jobs           HTTP 200,  31 bytes:  b'Passing data should be an array'
/sitemap.xml    HTTP 200,  3 <loc>,   every lastmod 2020-08-20
   /  ·  /how-it-works  ·  /post-job
/               HTTP 200, 327 209 bytes, 0 `JobPosting`, TWO internal links —
                both asset paths, so the navigation is in the bundle
```

> **`/jobs` is not empty and not refused: it is a framework error string served
> with a success code.** *«&nbsp;A readable body is not an answer — the code
> decides&nbsp;» has an inverse, and this is it: the code says 200 and the body
> says the handler broke.*

**Nothing measured here says the board has no advertisements**; it says the one
enumerable surface answers an error, the sitemap has been frozen for five
years, and the front page ships its routes inside a bundle. **Still
`indeterminate`, and now for a reason that names its own next step:** read the
bundle's route table, or find the API the front end calls.

*And the sitemap's own contents are the clearest thing on this host:
`/post-job` is in it and no job is.*

## 2026-09-14 10:49–10:51 UTC — a connected tab sees the same landing page

`https://www.rozgar.pk/` in a real browser renders the JavaScript
application the client's 327 KB carried: an Urdu landing («بہتر نوکری
ڈھونڈیں» — find a better job; «نوکری تلاش کریں» — search for a job;
«EMPLOYER»; «انسٹال ایپ» — install the app; «Rozgar is a service of …»)
with three links: `inapp://getToken`, `/how-it-works`, `/privacy-policy`.
The «search for a job» control changes nothing in a desktop tab; no
list, no count, no advertisement is reachable from the web. **Rozgar is a
mobile application with a web landing page, not a web board**: a route to
nothing (#404), `route: none` with that reason. What remains for
Pakistan on the web: `jobs-gov-pk` and the press republished on
`jobz-pk.md`; Rozee is excluded (2026-09-14).

## 2026-09-14 11:0x UTC — non faisable, validé par le propriétaire

**non faisable — validé par le propriétaire le 14.09.2026 (verbatim : « 1, 2, 3, 4, 5 => exclue »)** — relayed verbatim by the pilot (#315). What was measured above is the measurement; the word «closed» is the owner's, and he has given it: a mobile application with a web landing page — no list, no count, no advertisement reachable from the web (2026-09-14). The card stays as the record of the measurements; `route: none` is dated and motivated by this line, and the Atlas excludes the entry from the feasible denominator (#404). What would reopen it is written in the sections above; nothing is scheduled.

