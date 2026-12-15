# Board adapter — Indeed

<!-- verified: 2026-09-02 -->

<!-- hosts: my.indeed.com -->
<!-- countries: * -->
<!-- terms-read: permitted-in-writing · https://ch.indeed.com/legal?hl=en · 2026-12-13 -->

**Terms of use, read on 2026-12-13 at 10:44–10:45Z (#2273).** Two texts were read:
- `https://www.indeed.com/legal`, which this host served as `en-CH`;
- `https://ch.indeed.com/legal?hl=en`, the address the first page itself links for Switzerland.

Both carry the same clause in the Site Rules, under «DO NOT, directly or indirectly»: «Use any automated system (bots,
scrapers, spiders, AI or Agentic AI) to access, data-mine, or submit content to the Site, in bulk or otherwise, without
Indeed’s express written permission (we conditionally grant permission to crawl the Site solely as outlined in our robots.txt
file).» The sentence after it forbids crawling, scraping or extracting data from «any part of the Site», and access to train a
third-party AI model. A second clause forbids «automation, scripting, or bots to automate the Indeed Apply process»: applying
stays the user's own act.

The clause itself sends the reader to `robots.txt`. That file, read the same morning on both hosts (13 731 bytes, the same md5
`0467b41eb34b`), names our user agent in words. The group commented «Rules for traditional search engines and for
retrieval/grounding bots» lists `User-agent: Claude-User` and opens with `Allow: /`. Under that group, `allowed()` answers open
and certain on `/jobs?q=…&l=…` and on `/viewjob?jk=…`. `ClaudeBot` and `anthropic-ai` are in the «Foundational (Training)
bots» group, which does not bind a user's own search.

Allowed in writing: «# Rules for traditional search engines and for retrieval/grounding bots. … User-agent: Claude-User … Allow: /»

**The reading:** the more permissive text applies (Q52, `shared/reading-terms.md`): the terms grant crawling as `robots.txt`
outlines it, and `robots.txt` opens the site to `Claude-User` by name. The board is not off by default. It reads only what the
`Claude-User` group allows, in the user's own browser, and never applies on the user's behalf. If `Claude-User` leaves that
group, or the parenthesis leaves the terms, the clause applies in full and the board is to be turned off.

**Scope of this reading.** Only the Swiss terms, and the `www` page served for Switzerland, were read. Other country sites
were not, because their addresses are not linked from these pages. On 2026-12-13 `code-afrique` read `jp.indeed.com/legal`
(linked from rikunabi-next): personal, non-commercial use, and bots forbidden only to automate applications. `ru.indeed.com`
refuses every crawler in its `robots.txt` (below). A country whose own terms differ gets its own line here when it is read.
**Re-tested 2026-09-02: the browser requirement holds.** `ch.indeed.com/robots.txt` answers 200 in `text/plain` (13 097 bytes), so the rules are readable — but `ch.indeed.com/jobs?q=…` answers **HTTP 403** to a plain client. The listing needs the user's own browser, exactly as this file says.

Country-scoped: `ch.indeed.com`, `fr.indeed.com`, `www.indeed.com`… The search
domain is configured; ad URLs work from the generic `www.indeed.com` whatever
the country (verified: a Swiss ad opens identically from both).

**Verified against `ch.indeed.com` on 2026-08-26, re-verified 2026-08-28.**
Every selector below still holds. Selectors rot; re-check before trusting an old
note.

## Configuration

```yaml
boards:
  indeed:
    enabled: true
    domain: "ch.indeed.com"   # required — your country's Indeed
    language: "fr"            # optional, becomes hl=<language>
```

| Key | Required | Notes |
| :-- | :-- | :-- |
| `enabled` | yes | False or absent → not scanned |
| `domain` | yes | The country site the user actually browses. **No default**: guessing the country silently searches the wrong market. Read the host table above before writing this: `my.indeed.com` is not Malaysia, `us.indeed.com` does not exist |
| `language` | no | `hl=` parameter. Defaults to the site's own |

### The host is `<iso2>.indeed.com` — except where it is not

**`my.indeed.com` is not Malaysia.** At Indeed the `my.` prefix is *my
profile*: it answered `403` on 2026-09-02 and, when issue #64 measured it, a
`200` carrying **126 kB of login page** at `/robots.txt`. **Malaysia is
`malaysia.indeed.com`** — 13 097 bytes, `text/plain`, the same file as every
other country.

**Swept 2026-09-02, 55 ISO-2 codes plus three named hosts**, reading only
`/robots.txt`:

| | |
| :-- | :-- |
| Country sites on **one identical file** — md5 `674618fb2278`, 13 097 B | 49 codes, plus `malaysia.` and `www.` |
| **`th.indeed.com` diverges** — 13 164 B, four lines | one exception, and only just |
| **`ru.indeed.com` is `User-agent: * / Disallow: /`** — 25 bytes | **a total refusal**, on a host whose siblings are wide open |
| `gb` **redirects** to `uk.indeed.com` | both work; `uk` is the canonical |
| **`my`** | the profile login, not Malaysia |
| **`us`, `ke`** | **no such host** — the United States is `www.indeed.com` |

**So the pattern holds for 49 of 55 and the exceptions are not guessable.**
Check the host before configuring it, and check it by reading `/robots.txt`:
a country site answers `text/plain`, and anything else is a different product.
`shared/robots-policy.md` makes that a precondition (#60, #64) and
`skills/job-scan/scripts/_robots.py` enforces it at run time.

**And `ru.indeed.com` refuses every crawler.** The guard already stops there
— `User-agent: *` with `Disallow: /` is one of the two states `_robots.py`
refuses on — but the reason is worth knowing before somebody reads it as a
broken adapter.

## Prerequisites — read the bot-detection section first

1. **The Claude extension for Chrome**, installed and connected.
2. **Indeed challenges automated-looking traffic.** See below. This is the
   defining constraint of this adapter, not a footnote.
3. Whether browsing requires a login was **not verified** — the session used
   for verification was logged in throughout. Assume it may be needed.

## ⚠ Bot detection — the rule that overrides the rest

**Indeed serves anti-bot challenges, and this was observed in real use**: during
the very session that produced this adapter, the user hit a challenge and
solved it themselves.

**Never solve, click through, or work around a challenge.** Not a checkbox, not
an image grid, not a slider. When one appears:

1. Stop scanning. Do not retry, do not navigate elsewhere hoping to slip past.
2. Tell the user plainly: *"Indeed is showing me a human-verification
   challenge. It is yours to solve — open the tab, complete it, and tell me
   when it's done."*
3. Resume only when they confirm.
4. If it recurs in the same run, **stop for good** and say so. Repeated
   challenges mean the pace was wrong; hand the user the search URLs to browse
   themselves, and fall back to `cover-letter <ad URL>` for anything they find.

**The challenge markup has now been observed** — 2026-08-28, on the first
request of a re-verification run, before any pace could be at fault:

| Signal | Value |
| :-- | :-- |
| `document.title` | `Security Check - Indeed.com` |
| Body text | *"Vérification supplémentaire requise"*, followed by *"Voici votre Ray ID pour cette requête"* |
| `Ray ID` | a Cloudflare request id — the challenge is served by Cloudflare, not by Indeed itself |
| `.job_seen_beacon` | **0** |

**The detection rule below fired correctly on it**: zero cards, and `v[ée]rifi`
matched *Vérification*. That is the first time it has been checked against a
real challenge rather than reasoned about.

**It did not clear on its own.** The user solved it in the running session, and
the run resumed on the real results page. Do not wait one out.

Detect it by what is *missing* as much as by the wording, since the body is
localised:

```js
// Run this before trusting any extraction.
(()=>{const t=document.body.innerText.slice(0,1500);
 return JSON.stringify({
   cards: document.querySelectorAll('.job_seen_beacon').length,
   suspicious: /v[ée]rification|captcha|robot|human|unusual traffic|Cloudflare|Ray ID/i.test(t)
 });})()
```

**`suspicious` true means hand over to the user**, never improvise around it.

**Zero cards alone is not a challenge.** Read it with the zero-result check of trap 1 below (`aucun_resultat`, with its positive witness that this is the results page). That check tells a real zero from a page that is not the board. A real zero counts for THAT search only, and only if its URL carries no `fromage` (see «Building a search URL»). Zero cards that the check does not explain still go to the user. (2026-12-15, #2428.)

**The stem was `v[ée]rifi` until 2026-12-15.** It also matched «Vérifiez l'orthographe», the spelling hint on Indeed's ordinary no-results page, so every genuine zero read as a challenge (#2428). It is now `v[ée]rification`, the word of the challenge observed on 2026-08-28 («Vérification supplémentaire requise»), and `Ray ID` is added from the same page.

**Pace accordingly.** Indeed is the least tolerant board that ships here: a few
searches per run, several seconds between page views, and no batch-opening of
results. The throttle lands on the user's own account and IP.

## Building a search URL

```
https://<domain>/jobs?q=<terms>&l=<place>&hl=<language>
   &sort=date      # newest first. Use THIS for recency (2026-12-15, #2428)
   &radius=25      # around the location. Accepted; the UNIT (km or miles) was
                   # not verified, so treat it as approximate, never as the
                   # commute rule
   &start=10       # pagination, 0-indexed by result count (10 per step)
```

Verified: `?q=développeur PHP&l=Suisse` returns results; `&start=10` returns a
different first ad, so paging works; `&radius=25` is accepted.

**Never add `fromage=` (posted within N days): since 2026-12-15 it gives a FALSE ZERO** (#2428). It was accepted
with `7` on 2026-09-02. On 2026-12-15 around 07:00 UTC, in the user's own logged-in Chrome with no challenge on any
page, `ch.indeed.com`, same term, same place, consecutive views:

| Parameters after `q=informatique&l=Lausanne, VD&hl=fr` | Result |
| :-- | :-- |
| none | «plus de 50 emplois», 15 cards |
| `&sort=date` | 15 cards |
| `&fromage=1&sort=date` | the no-results page, 0 cards |
| `&radius=50&fromage=3` | the no-results page, 0 cards |

Three more searches with `fromage=1` were zero too: 5 of 5 with it, against 2 of 2 with cards without it. The page
looks like an empty market. It shows Indeed's no-results banner and the «Emplois similaires» block, with no error.

**Instead:** `&sort=date`, newest first. The run that found this read the first page so, and no publication date was available to it, so the N-day window could not be applied: say that in the run, never present the page as «the last N days».

**Not established:** whether Indeed dropped the parameter or only `ch.indeed.com` refuses it; whether `radius` plays
a part (`fromage=1` without it was already zero); other domains. Measure before writing `fromage` back here.

Roughly **10 to 16 cards** hydrate per page — enough that a broad search plus
paging beats many narrow ones.

**The remote filter is an opaque `sc=0kf:attr(...)` token that was NOT
verified.** Do not guess it. Filter remote work from the card text instead —
but **not on the exact string `Travail à domicile`**, which is only one of three
forms. Observed on a single page of ten cards, 2026-08-28:

| Card text | Reading |
| :-- | :-- |
| `Travail à domicile` | home office, standing alone |
| `Télétravail à Lausanne, VD` | remote — **and the town is fused into the marker** |
| `Travail hybride à Le Vaud, VD` | hybrid, town fused the same way |

Matching `Travail à domicile` exactly therefore **misses the most remote ads of
the three**, silently. Match on the stem instead —
`/t[ée]l[ée]travail|à domicile|hybride/i` — and read the work mode from the ad
text, never from the marker alone. The fused town is not a location field: the
card's own location line is.

## The ad id and its URL

The id is `data-jk` on the card's title link — 16 hex characters:

```
<a id="job_c8a3978553801746" data-jk="c8a3978553801746" class="jcs-JobTitle …">
```

In the ledger it is recorded **prefixed**, as `indeed:<jk>`. Rebuild the URL:

```
https://www.indeed.com/viewjob?jk=<jk>
```

The generic domain resolves a country ad correctly — verified on a Swiss job
from `www.indeed.com`. **Never return a URL from page JS**; read `data-jk` and
rebuild.

## Extracting search results

**Check the no-results banner first — see trap 1. Then filter before you
extract — see trap 5: every page carries a decoy card, and this snippet used
to harvest it. And cut at the suggestions heading — see trap 1 again (#585):
a page WITH results carries the «Emplois similaires à ceux consultés» block
too, and its cards are recommendations from the browsing history, not
answers to the query.**

```js
(()=>{
  const all=[...document.querySelectorAll('.job_seen_beacon')];
  // trap 5 — the decoy: 0×0 on screen (the discriminant), and, as checks,
  // a single-line innerText and a hand-made data-jk
  const real=all.filter(c=>{const r=c.getBoundingClientRect();
                            return r.width>0 && r.height>0;});
  // #585 — the suggestions block: a heading «Emplois similaires à ceux
  // consultés» (hl=fr; the English form not measured — the likely wordings
  // are listed), and EVERY card after it in document order is a
  // recommendation, whatever the page says above. The cut is the heading.
  const heads=[...document.querySelectorAll('h1,h2,h3,h4')]
    .filter(e=>/similaires à ceux consult|Emplois similaires|Jobs similar to|Similar jobs|based on your (?:search|browsing) history/i.test(e.innerText||''));
  const h=heads.length?heads[heads.length-1]:null;
  const results=h?real.filter(c=>!(h.compareDocumentPosition(c)&Node.DOCUMENT_POSITION_FOLLOWING)):real;
  const nl=c=>(c.innerText.match(/\n/g)||[]).length;
  const rows=results.map(c=>{
    const a=c.querySelector('[data-jk]');
    const p=c.innerText.split('\n').map(s=>s.trim()).filter(Boolean)
            .filter(s=>!/^(Candidature simplifiée|nouveau|Publiée|Employeur actif|PostulerEnregistrer|Enregistrer)/i.test(s));
    return {i:a?a.getAttribute('data-jk'):null, s:p.join(' · ').slice(0,180), nl:nl(c)};
  });
  return JSON.stringify({
    emitted: rows.length,
    dropped_by_geometry: all.length-real.length,
    // the two secondary signatures, counted on what was DROPPED — a check
    // that the geometry dropped the decoy and not a real card
    dropped_single_line: all.filter(c=>!real.includes(c) && nl(c)<=1).length,
    kept_single_line: rows.filter(r=>r.nl<=1).length,   // must be 0
    // #585 — the suggestions block: its heading (null when none was found —
    // then NOTHING was cut, and a page that has the block passes whole), and
    // the visible cards after it that this run left out
    suggestions_heading: h?h.innerText.trim().slice(0,60):null,
    suggestions_dropped: real.length-results.length,
    rows
  });
})()
```

**Read the counts before the rows — four now.** `suggestions_heading: null`
means no heading was found, so nothing was cut: on a page that shows the
block, that is the filter that has stopped working (a wording change, a
tag change), not a clean page; `suggestions_dropped` is what the cut left
out. Measured 2026-09-14 (#585) on `?q="Full Stack"&l=Lausanne, VD`: 10
visible cards, the `<h2>` «Emplois similaires à ceux consultés», **5 of the
10 after it** — and the same four cards (Academic Work ×3, ALBEDIS) closed
three disjoint searches («Tech Lead», «Full Stack», «CTO») word for word,
with different ones ten minutes later on the same URL: recommendations,
not results. *2026-09-21 09:19 UTC, the same URL in the candidate's own
Chrome through the extension: `ch.indeed.com` answered «Security Check -
Indeed.com», a challenge — consigned, not defeated, so the cut was not
re-run on a live page that day; it was run in `node` on stub cards, both
ways (with the heading: 2 emitted of 4 visible, 2 dropped; without: 4, 0,
heading null) — the guard
`IndeedsExtractionCutsAtTheSuggestionsHeadingOnEveryPage` reads the
snippet from this card and does the same on every run where `node` is.* `dropped_by_geometry: 0` on a page
that carries a decoy is a filter that has stopped working, and nothing else
would say so — every measured page since 2026-08-27 carried at least one
(five over eight searches, one per page over four pages, one apiece over
two). `kept_single_line > 0` is a real card the line-break check would have
questioned: look at it before trusting it. **Both counts are printed so that
a filter that silently passes everything cannot look like a clean page.**

**What this filter rests on, with its denominator.** The geometry signal —
`getBoundingClientRect()` returning **0 × 0** — was measured on 2026-09-09
by session `18`: **4 pages of `ch.indeed.com`, 4 decoys, one per page, all
four at 0 × 0**, all four passing every visibility test (`display: block`,
`visibility: visible`, `opacity: 1`, no `aria-hidden`), all four with a
rotated-alphabet `data-jk` and a single-line `innerText` cloning the card
above. One domain, four pages, one day. *Issue #199.*

**Exercised on a live page on 2026-09-12** — `ch.indeed.com/jobs?q=développeur&l=Lausanne`,
09:43 UTC, the user's own Brave through the Chrome extension, the snippet
above run verbatim: **`total: 16, emitted: 15, dropped_by_geometry: 1,
dropped_single_line: 1, kept_single_line: 0`.** The dropped card was
`data-jk` `789abcdef0123456` (a rotated alphabet), **0 × 0**, `display:
block`, `visibility: visible`, `opacity: 1`, no `aria-hidden`, `innerText`
on one line cloning the real card just above it (`8cdbd91554614f65`,
"Formateur / développeur C++", 468 × 145); the fifteen real cards measured
468 × 113 to 468 × 201, and the decoy's id is absent from the rows. **So the
geometry filter SEPARATES on a live page, and the two secondary signatures
agree with it** — one page, one domain, one day more (five pages of
`ch.indeed.com` now, 09.09 and 12.09). No anti-bot control appeared; the
listing rendered directly. *This is the line #199 said it would close on.*

*Before that:* on 2026-09-11 the snippet was assembled from the 09.09
measurement and the 08.27/09.05 line-break filter and could not be run —
the Chrome extension was not connected. What WAS exercised on 2026-09-11, in `node` on three stub
cards (a real 4-line card at 600 × 120, a decoy clone at 0 × 0, a real
one-line card): `emitted: 2, dropped_by_geometry: 1, kept_single_line: 1`,
the decoy's id absent from the rows — and with the geometry test mutated
to `true`, `emitted: 3, dropped: 0`. *That tests the snippet's logic, not
Indeed's page.*

Sample output of the pre-filter version, verbatim from a real run (the
rows' shape is unchanged; the counts are new):

```
{"i":"c8a3978553801746","s":"Développeur Informatique · QUARIQ · Travail hybride à 1228 Plan-les-Ouates, GE · 100% +1"}
{"i":"9ebfecb5d0e02ee4","s":"Mission Plugin Developper - 2 mois prolongeable - 40% · Academic Work · Lausanne, VD · 100% · Travail à domicile"}
```

## Reading one ad

**The standalone ad page renders fully** — `navigate` and read, no click-through.
**Read the page's own `JobPosting` first; the CSS hooks change under you.**
Measured 2026-09-21 09:3x UTC (#824), two live `ch.indeed.com/viewjob` pages in
the candidate's Chrome: the five selectors this card carried since 2026-08-26
(`#jobDescriptionText`, `jobsearch-JobInfoHeader-title`,
`inlineHeader-companyName`, `inlineHeader-companyLocation`,
`#salaryInfoAndJobType`) **all return `null`**, and so does `h1` — there is no
`<h1>`. What is there: a `script[type="application/ld+json"]` **JobPosting**
(title, hiringOrganization, jobLocation, baseSalary, datePosted,
employmentType, `applicantLocationRequirements`, `jobLocationType`,
description) and a `div.simple-job-description-html` with the body text.

```js
(()=>{
  const body = document.body.innerText || '';
  // 1 — the page's own JobPosting: the only hook that is not a CSS class
  let ld = null;
  for (const e of document.querySelectorAll('script[type="application/ld+json"]')) {
    try { const o = JSON.parse(e.textContent); if (o && o['@type'] === 'JobPosting') { ld = o; break; } } catch (x) {}
  }
  // 2 — the description element (NOT under #jobDetailsSection: measured, its
  //     ancestors are unnamed css-* divs, and that id is absent from some pages)
  const el = document.querySelector('.simple-job-description-html');
  // 3 — the text fallback: the localized «job description» heading in body text
  const H = /Description du poste|Job description|Stellenbeschreibung|Descrizione del lavoro|Descripción del empleo/;
  const m = body.match(H);
  const txt = m ? body.slice(body.indexOf(m[0])) : '';
  const strip = h => (h || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  return JSON.stringify({
    t:    ld && ld.title || (document.title.split(' - ')[0] || null),
    co:   ld && ld.hiringOrganization && ld.hiringOrganization.name || null,
    loc:  ld && JSON.stringify(ld.jobLocation && ld.jobLocation.address || null),   // Indeed's, not the employer's — see trap 6
    mode: ld && ld.jobLocationType || null,                    // TELECOMMUTE when the ad is remote
    alr:  ld && JSON.stringify(ld.applicantLocationRequirements || null),
    pay:  ld && JSON.stringify(ld.baseSalary || null),
    posted: ld && ld.datePosted || null,
    expired: /Cette offre a expiré sur Indeed|This job has expired on Indeed/i.test(body),
    d:    strip(ld && ld.description) || (el ? el.innerText.replace(/\s+/g, ' ').trim() : '') || txt.replace(/\s+/g, ' ').trim(),
    source: ld ? 'ld+json' : (el ? 'simple-job-description-html' : (txt ? 'body-text' : null)),
    body_len: body.length                                        // 0 selectors + a long body = stale hooks, not an empty page
  });})()
```

**This block returns `d` with no bound, and `javascript_tool` stops at 1 000
characters** — whole result, framing included, then a literal `[TRUNCATED]`,
measured 2026-11-01 (`shared/page-js-output-ceiling.md`). So a description
longer than that comes back as a prefix inside unterminated JSON, with nothing
in the output saying so. **Read the description with `get_page_text`** and keep
page JS for the short structural fields. *The snippet is left as it stands: it
was measured for this board on its own day, and changing it belongs to the run
that re-measures it.*

**Read `source` and `body_len` before the fields.** `source: null` with a
`body_len` in the thousands is **stale hooks, not an empty page** — which is
exactly how the 2026-08-26 snippet failed silently for a month. Measured
2026-09-21: an ad served live answered `ld+json`, 2 623 characters of
description; an **expired** ad (`jk=f6140fe77fbe011c`, «Cette offre a expiré
sur Indeed») carried **no JobPosting at all**, kept its
`.simple-job-description-html`, and its text still read as if open — so
`expired` is read before anything is written to the ledger.

## Traps

**1. Every page can render the suggestions block — the zero-result page
renders nothing else.** This is the dangerous one. `?q=laravel&l=Lausanne`
returns the banner *"ne donne aucun résultat"* **and six `.job_seen_beacon`
cards with valid `data-jk`** — "Emplois similaires à ceux consultés",
suggestions based on browsing history, not results. Harvest them and you
inject six unrelated ads into the ledger, attributed to a search they never
matched, with nothing to show anything went wrong. **And a page WITH results
carries the same block below them** (#585, 2026-09-14: 5 of 10 visible
cards on a «Full Stack» page followed the heading; the same four cards
closed three disjoint searches). The zero page was where the block was first
seen, not the only page that has it: **the cut is the heading**, and the
extraction snippet above makes it on every page.

**Always check the banner before extracting — AND the check must say WHICH PAGE
it read, in the same output.** *The earlier form of this snippet was a bare
predicate:*

```js
/ne donne aucun résultat|aucun résultat|did not match any jobs/i.test(document.body.innerText)
```

**A bare `false` conflates «there are results» with «this is not the results page
at all» — a block page, an error page, an interstitial.** *Nothing raises,
nothing is missing, and the procedure goes on to extract from a page that is not
the board.* **And `document.body.innerText` can be structurally mute: measured on
2026-10-06 on another template it returned 291 and 407 characters for pages whose
`textContent` held 257 604 and 151 976, with sixty adverts in the DOM
throughout** — so a banner can be present on the page and absent from the string
this predicate reads.

```js
(() => {
  const it = document.body.innerText || "", tc = document.body.textContent || "";
  const src = tc.length > it.length ? tc : it;          // l'instrument se CHOISIT
  return JSON.stringify({
    // l'IDENTITE de la page, dans la MEME sortie que le verdict
    titre: document.title, h1: ((document.querySelector('h1')||{}).innerText||"").slice(0,60),
    // un TEMOIN POSITIF que c'est bien la page de resultats
    est_la_page_de_resultats: !!document.querySelector('#jobsearch, [id^=job_], .jobsearch-ResultsList, [data-testid*=result]'),
    innerText: it.length, textContent: tc.length,
    aucun_resultat: /ne donne aucun résultat|aucun résultat|did not match any jobs/i.test(src)
  });
})()
```

**Lecture, et les trois cas ne se confondent plus&nbsp;:**

| ce qui sort | ce que ça veut dire |
| :-- | :-- |
| témoin **vrai**, `aucun_resultat` **vrai** | la recherche ne rend RIEN — zéro, et on passe |
| témoin **vrai**, `aucun_resultat` **faux** | il y a des résultats — on extrait |
| témoin **faux** | **ce n'est pas la page des résultats** — on n'extrait pas, on ne consigne pas zéro, et on dit ce que `titre` et `h1` portaient |

> **Un zéro consigné sans témoin positif est «&nbsp;un zéro qui affirme au lieu de
> manquer&nbsp;»&nbsp;: la sortie d'un board vide et celle d'une page refusée sont
> identiques.** *Et un compte pris sur une page de blocage n'échoue pas — il rend
> ZÉRO, qui est un entier comme un autre.*

*Le sens d'échec de la forme nue était favorable par CHANCE et non par
construction&nbsp;: elle rend `false` sur une page muette, donc elle n'invente pas un
zéro — mais elle laisse extraire d'une page quelconque, et elle rendrait `true` sur
une page d'erreur dont le texte contient «&nbsp;aucun résultat&nbsp;».* **Relevé par `ab` en
balayant les sept fiches qui portent `innerText`, et corrigé ici&nbsp;; `linkedin.md`
porte déjà un témoin (`knownLanguage`) et n'est pas touché.**

**2. `#salaryInfoAndJobType` mixes salary and workload** *(the selector itself
is gone since 2026-09-21 — the reading is `baseSalary` in the JobPosting and
the «- 100%» line of the header; the mixing is the same)*. It returned `100%` on
one ad (a workload) and a salary range on another. Parse it, do not assume which
one you got, and never report a workload as a salary.

**6. A card's location and currency are where Indeed FILED the ad, not where
the employer is.** Measured 2026-09-21 (#825) on `jk=502a43b1ce23f2fb`,
`ch.indeed.com`: the header, the page title and **the page's own JobPosting**
all say `addressLocality: "Full"`, `addressRegion: "AG"`,
`addressCountry: "CH"` and `baseSalary` **80 000–130 000 CHF/year** — for
**Whova**, whose own description reads «the San Diego Business Journal's Best
Places to Work in San Diego». The ad is `jobLocationType: TELECOMMUTE` with
`applicantLocationRequirements: {Country: Switzerland}`: a remote posting
filed against the searcher's country, with the pay converted into the local
currency. **So the structured data is not a witness here** — it carries
Indeed's filing, not the employer's address, and a Swiss commune of 1 000
souls is what a commute filter would read. **Before writing a location or a
salary from an Indeed ad: read `jobLocationType` and
`applicantLocationRequirements`, look for a city in the description, and
confirm on the employer's own posting** (`cover-letter` step 1a compares the
place and the mode for exactly this reason). A converted salary is a figure
Indeed computed, never a figure the employer wrote.

**3. The location carries a postcode** — `1228 Plan-les-Ouates, GE`,
`1003 Lausanne, VD`. Like jobup, that is exactly what an unemployment-office
declaration needs and what most boards omit. **Capture it while the ad is open**
(see `shared/modules/job-room-ch.md`).

**4. Opening a search auto-selects the first ad**, appending `&vjk=<jk>` to the
URL and opening a side panel. Harmless, but do not mistake that id for a
selection you made.

**5. Some result cards are fabricated duplicates.** Observed live on
`ch.indeed.com` on 2026-08-27: **five cards across eight searches** carried
hand-made `data-jk` values — `a1b2c3d4e5f67890`, `abcdef0123456789`,
`0f1e2d3c4b5a6978`, `789abcdef0123456`, `cdef0123456789ab` — each **cloning the
real ad immediately above it**. Ingest them and the ledger gains phantom rows
pointing at ad URLs that do not exist.

They were inspected: no hidden instructions, no URLs, no injected markup beyond
the duplication. Treat them as bad data, not as an attack — but **never harvest
them**.

Two signals, in order of reliability:

- **The card's text has no line breaks.** A real card's `innerText` splits into
  title / company / location / workload; these come back as one concatenated
  string. This is the robust test, because it does not depend on the id's shape.
- The `data-jk` is a hand-made pattern rather than random hex — sequential
  (`abcdef0123456789`), rotated (`cdef0123456789ab`) or interleaved
  (`a1b2c3d4e5f67890`). Useful for recognising one by eye, too brittle to filter
  on.

Filter on the line-break count — verified over eight searches on 2026-08-27:
it removed all five fabricated cards and kept every genuine one:

```js
[...document.querySelectorAll('.job_seen_beacon')]
  .filter(c => (c.innerText.match(/\n/g) || []).length > 1)
```

**And since 2026-09-09 the discriminant is the GEOMETRY, with the line
breaks and the id shape demoted to checks** (#199). Measured by session
`18` on four pages of `ch.indeed.com`, one decoy per page: the decoy
**carries the same class as the real cards and passes every visibility
test** — `display: block`, `visibility: visible`, `opacity: 1`, no
`aria-hidden` — and the one thing that separates it is
`getBoundingClientRect()` at **0 × 0**. Its `data-jk` was, all four times, a
rotation of the hexadecimal alphabet (`456789abcdef0123`,
`abcdef0123456789`, `cdef0123456789ab`) or the interleaved form
(`0f1e2d3c4b5a6978`), and its `innerText` cloned the card above without a
line break — the two signatures of 08.27 and 09.05, again. **A signature of
the id is a property of the day; the geometry is what makes the card
invisible to a person and visible to a script, which is what a decoy is
for.** So the extraction snippet under *Extracting search results* now
filters on `width > 0 && height > 0` first, and prints the line-break count
of what it kept and what it dropped as the check that the two signals still
agree. **It has not been exercised on a live page since it was written** —
see that section for what is measured and what is not.

> **A decoy is not noise: it is a test, and harvesting it is the failing
> answer.** Emitting its id into the ledger is what marks the client as an
> automaton — that is, most likely, what the card exists for.

**Re-measured 2026-09-05, and the ranking of the two signals is now load-bearing
rather than a preference.** Two searches on `ch.indeed.com`, sixteen cards each:
one fabricated card apiece — `789abcdef0123456` (Geneva, index 13) and
`123456789abcdef0` (Lausanne, index 2). Both cloned the card immediately above,
**text identical after whitespace is stripped**, and both signals coincided on
every card: *rotation id ⇔ single-line `innerText`*. Genuine cards ran 3 to 7
lines, so the `> 1` line-break filter separated them with margin.

**And the repair that suggests itself does not work.** The fabricated card's own
links sometimes carry the cloned ad's real `jk` — Geneva's index 13 held
`fb99e059bea7e87e`, which is index 12's id — so "take the second `jk` from the
card's `href`s" looks like a fix. **On the Lausanne page the same card's links
held the placeholder and nothing else.** The fallback finds nothing there, and
where it does find something it assigns an id that already belongs to another
row.

**These cards are not ads with a broken id. They are a second rendering of the
ad above.** The action is to drop them, never to repair the identifier — which
is why the line-break test, and not the id's shape, is the one to filter on.

**A note on reading these cards.** Dumping a list of raw `data-jk` values or a
card's `innerHTML` can trip the extension's own content filter, which returns
`[BLOCKED: Cookie/query string data]` — sixteen-character hex strings look like
session tokens to it. That is the filter doing its job, not evidence about the
card. Extract the fields you need rather than raw markup.

## Applying

Cards can carry *Candidature simplifiée* (Indeed's in-site apply). **That flow
was not verified**, so this adapter documents scanning only. Hand the user the
ad URL and the files; do not improvise a submission — an application sent wrong
is not recoverable.
