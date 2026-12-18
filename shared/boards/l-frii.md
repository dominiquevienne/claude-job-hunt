# Board measurement — YOP L-FRII (`yop.l-frii.com`): a West African news site with its own «Offres d'Emplois» section, kept apart from tenders, scholarships and internships — **refused to our client (429 ×2, Cloudflare), served in a tab**

<!-- verified: 2026-12-18 -->

<!-- hosts: yop.l-frii.com -->
<!-- script: none -->
<!-- countries: BF -->
<!-- terms-read: competing-use · https://yop.l-frii.com/cgu/ · 2026-12-12 -->
<!-- content: measured · **a real tab, 2026-12-18 08:49 UTC, no challenge: `/offres-emploi/` lists 24 posts of the `emploi` type, each with its link and publication time, and writes its own pager to page 3 791; three posts read with the card's snippet give their deadline, number of positions and country (#2058)** · 2026-12-18 -->
<!-- content: indeterminate · **our client: an advert URL named in search results, 429 ×2, 162 B, the same md5 7f44c7691673 both times (19:27:31Z, 19:27:55Z), `server: cloudflare`, a bare nginx «429 Too Many Requests» page, not a challenge; the guard's `robots.txt` read also answered 429 (`no-rules-429`, an absence of rules under #283). ONE tab `navigate` on that advert (bound 0): served, no interstitial; it redirected to the root slug. The site's own menu writes `/offres-emploi/`, `/appels-offres/`, `/bourses-etudes/`, `/offres-stages/` as separate sections. A SECOND tab `navigate` on `/offres-emploi/` (pilot, 2026-12-09; no click): «Offres d'Emplois – YOP L-FRII», served, no interstitial; **24 posts in the page's own listing (`main.site-main`), all dated 2026-12-09**; an `<a>` pager written by the page, `/offres-emploi/page/N/`, up to **3769**; sidebar headlines (football) sit outside the listing and are not posts of the section. The list is server-rendered HTML; the page also declares `/feed/` and `/wp-json/` (WordPress), which we did not call** · 2026-12-09 -->
<!-- witness: none — the section states no total; 3769 pages × 24 is a page count, not a count of live offers · 2026-12-09 -->
<!-- route: browser · 24 · 2026-12-18 -->

**What it is:** a news and opportunities site («YOP L-FRII») that files job offers in a section of
their own. Search results show it carrying Burkina Faso notices (ABBEF, the Swiss cooperation programme,
the energy ministry, PREGOLS). **Its scope is regional, not national**: the 24 posts of 2026-12-09 name employers across West Africa
and international NGOs (SUNU Assurances Vie Niger, CARE Bénin-Togo, AfricaRice, UNICEF, PAM…), and one
post can cover several posts and countries. `countries: BF` is the measured advert, not the site's scope.

**Measured 2026-12-09, level 5 for Burkina Faso.** See `content:`. Tenders, scholarships and
internships are other sections of the site. **They are never mixed with job offers.**

**Route (validated by the pilot, 2026-12-09; #2058):** `/feed/` also answered 429 (162 B, md5
7f44c7691673, 19:34:23Z), so it is browser only. the data address is the listing's own HTML pager, so
the route is browser only (our client gets 429). Posts carry their date in the title. The pager's depth
(3769) is an archive: anything past its deadline is counted apart, never emitted. A post for N
positions is one row with N as a field.

**Never:** tenders, scholarships, internships, sign-in, any attempt past a refusal.

## The browser recipe (2026-12-18, #2058)

Measured in a tab on 2026-12-18, 08:49–09:0xZ, no challenge: `/offres-emploi/` lists **24 posts**
(`main.site-main article.type-emploi`), each with its link and a `<time datetime>`, and no excerpt. The page writes its
own pager, `/offres-emploi/page/N/`, to **3 791** that day. The deadline and the number of positions are only in each
post (`.entry-content`), in several forms: «Date limite de dépôt de candidature le 31 décembre 2026», «Période d’ouverture
: 17/12/2026 – 31/12/2026», headed positions «POSTE 1 :», «POSTE 2 :», a count in the title («la SBEE recrute 10 agents»),
the country as «Lieu : Mali» or as the title's lead («Bénin : …»).

**1. The list, page by page.** Open `https://yop.l-frii.com/offres-emploi/`, `computer{wait:5}`, then run this snippet.
`DAYS` is the run's window on the publication date; `FROM` walks the kept rows six at a time (`javascript_tool` returns
at most 1 000 characters, `shared/page-js-output-ceiling.md`). **Only this section is read**: the selector holds the
`emploi` post type, so the sidebar headlines, tenders, scholarships and internships never enter.

```js
(() => {
  const DAYS = 7, FROM = 0, SLICE = 6, NOW = Date.now();
  const arts = [...document.querySelectorAll('main.site-main article.type-emploi')];
  const rows = arts.map(a => {
    const l = a.querySelector('h2 a, h3 a'), t = a.querySelector('time[datetime]');
    return [((l && l.getAttribute('href')) || '').replace(/^https?:\/\/[^/]+/, ''),
            t ? t.getAttribute('datetime').slice(0, 10) : ''];
  });
  const age = d => (NOW - Date.parse(d + 'T00:00:00Z')) / 864e5;
  const dated = rows.filter(r => r[0] && r[1]);
  const kept = dated.filter(r => age(r[1]) <= DAYS);
  const pages = [...document.querySelectorAll('a[href*="/offres-emploi/page/"]')]
    .map(a => +((a.getAttribute('href').match(/\/page\/(\d+)\//) || [])[1] || 0));
  return { posts: arts.length, undated: rows.length - dated.length, inWindow: kept.length,
           older: dated.length - kept.length, lastPage: Math.max(0, ...pages),
           rows: kept.slice(FROM, FROM + SLICE) };
})()
```

Go to the next page **only by the pager the page writes** (`/offres-emploi/page/2/`, then 3, …), and stop at the first
page where `inWindow` is 0: the list is newest first, and what follows is the archive. Never `/wp-json/`, never `/feed/`.

**2. One post.** Open each kept row's own address, `computer{wait:5}`, then run this snippet (same `DAYS`):

```js
(() => {
  const DAYS = 7, TODAY = new Date().toISOString().slice(0, 10);
  const M = {janvier:1, fevrier:2, mars:3, avril:4, mai:5, juin:6, juillet:7, aout:8,
             septembre:9, octobre:10, novembre:11, decembre:12};
  const body = document.querySelector('.entry-content');
  if (!body) return { error: 'no .entry-content' };
  const tx = body.innerText, iso = (y, m, d) => y + '-' + String(m).padStart(2, '0') + '-' + String(d).padStart(2, '0');
  const fold = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  let deadline = null, kind = 'none';
  for (const line of tx.split('\n')) {
    if (deadline) break;
    const p = line.match(/P[ée]riode d.ouverture\s*:.*?[–-]\s*(\d{1,2})\/(\d{1,2})\/(20\d\d)/i);
    if (p) {
      const a = +p[1], b = +p[2];
      if (a > 12) { deadline = iso(p[3], b, a); kind = 'dd/mm'; }
      else if (b > 12) { deadline = iso(p[3], a, b); kind = 'mm/dd'; }
      else kind = 'ambiguous';
      continue;
    }
    if (!/(date limite|cl[oô]ture|au plus tard|jusqu.au|avant le|deadline)/i.test(line)) continue;
    const w = fold(line).match(/(\d{1,2})(?:er)?\s+(janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre)\s+(20\d\d)/);
    if (w) { deadline = iso(w[3], M[w[2]], w[1]); kind = 'written'; continue; }
    const n = line.match(/(\d{1,2})\/(\d{1,2})\/(20\d\d)/);
    if (n && +n[1] > 12) { deadline = iso(n[3], n[2], n[1]); kind = 'dd/mm'; }
    else if (n) kind = 'ambiguous';
  }
  const h = document.querySelector('h1.entry-title, h1'), title = h ? h.textContent.trim() : '';
  const inTitle = +((title.match(/recrut\w*\s+(\d{1,4})\s+(?!ans\b)/i) || [])[1] || 0);
  const headed = new Set([...tx.matchAll(/POSTE\s*(\d+)\s*:/gi)].map(m => m[1])).size;
  const positions = Math.max(1, headed, inTitle);
  const lead = (title.match(/^([A-ZÀ-Ý][\wÀ-ÿ' -]{2,24}?)\s*:/) || [])[1];
  const countries = [...new Set([...(lead ? [lead] : []),
    ...[...tx.matchAll(/(?:^|\n)\s*(?:Lieu d.affectation|Lieu|Pays)\s*:\s*([^\n]{1,40})/gi)].map(m => m[1].trim())])].slice(0, 5);
  const t = document.querySelector('article time[datetime], time.entry-date');
  const pub = t ? t.getAttribute('datetime').slice(0, 10) : null;
  const old = pub ? (Date.parse(TODAY) - Date.parse(pub)) / 864e5 > DAYS : true;
  return { title: title.slice(0, 120) || null, pub, deadline, kind, positions, countries,
           expired: deadline ? deadline < TODAY : old,
           why: deadline ? 'deadline' : 'window' };
})()
```

- `deadline` is read only where the post writes it: a French date after «date limite», «clôture», «au plus tard»,
  «jusqu’au», «avant le»; a `jj/mm/aaaa` whose first number is above 12; or the end of a «Période d’ouverture». **When
  both numbers are 12 or under, the day and month cannot be told apart** : `kind: "ambiguous"`, no deadline, and the window
  decides. A label is not trusted either: the embassy post writes «Format MM/JJ/AAAA» beside «17/12/2026 – 31/12/2026».
- `expired` is the deadline passed, or, with no deadline, a publication older than `DAYS`. **An expired post is
  counted apart, never emitted.**
- `positions` is the largest of the headed positions, the count in the title, and 1. **A post for N positions is ONE
  row with `positions: N`**; several countries stay one row with `countries` as a field.

**3. The run line**, written as it is counted:

```
L-FRII: read P pages, emitted E, expired X, multi-position M (window DAYS days; O older posts on the last page, not opened)
```

**Pace:** one page view per post, about 8 s apart; the site answers 429 to our client, so nothing goes past the tab.

**Measured on 2026-12-18:** the list with `DAYS = 1`, page 1, 24 posts in the window, `lastPage` 3 791; the post snippet as written above on three posts:
the ACF post, `deadline` 2026-12-31 (written), 2 headed positions, «Lieu : Mali»; SBEE, 2026-12-22 (written), 10 in the
title, Bénin; the embassy post, 2026-12-31 read as `dd/mm`, 1. An earlier version read MSF-OCBA as 2027-01-06 (written), 1.

## What the terms of use say

Read on 2026-12-12, in a tab: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«L’utilisateur s’engage à ne pas perturber le fonctionnement du site, contourner ses protections, extraire massivement
ses données ou réutiliser ses contenus à des fins commerciales sans autorisation.» No robot is named. **The reading
applied:** one person reading for their own search extracts nothing en masse and reuses nothing commercially.
