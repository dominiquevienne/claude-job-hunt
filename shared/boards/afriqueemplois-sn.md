# Board adapter — Emplois Sénégal (`afriqueemplois.com/sn`, Senegal): the Afrique Emplois network's Senegalese front, «1102 offres» — **15 cards on the front, 9 of them «EXCLUSIF»; route measured once, 18:06:47Z, not run as an adapter**; adapter `afriqueemplois_sn.py` (#2619), off by default

<!-- verified: 2026-12-20 -->

<!-- hosts: afriqueemplois.com -->
<!-- script: afriqueemplois_sn.py -->
<!-- countries: SN -->
<!-- terms-read: forbids-automation · https://afriqueemplois.com/conditions-utilisation · 2026-12-13 -->
<!-- terms: forbids-automation · § 4.2 «Usages interdits» · 2026-12-13 -->
<!-- content: measured · **one Q56 read of `/sn`, 2026-12-20 18:06:47Z, `fetch-body.py` under Claude-User (the development pause lifted by the pilote for it, put back after): 200, 259 558 B, «1102 offres» and `numberOfItems: 1102`, 15 job cards linking `/sn/post/<id>` (9 marked «EXCLUSIF»), 5 category links. Route measured once, 18:06:47Z, not run as an adapter** · 2026-12-20 -->
<!-- witness: the front's own «1102 offres», beside the cards it serves · 2026-12-20 -->
<!-- route: http · 15 · 2026-12-20 -->

**What it is:** the Senegalese front of the Afrique Emplois network, served on `afriqueemplois.com/sn`. Its title is
«Emplois Sénégal», and its canonical is `https://emploisenegal.sn/`, which redirects here (measured 2026-09-07,
`emploisburkina.md`). It is a board distinct from `emploisenegal.com` (`emploisenegal.md`). The network's root,
`afriqueemplois.com/`, is Emplois Burkina's front (`afriqueemplois.md`). Issue #2619.

## Refused in writing by the publisher

The publisher refuses automated access in its «Conditions d’utilisation», § 4.2 «Usages interdits»:

> «Utiliser des systèmes automatisés pour accéder au Site»

In English: using automated systems to access the Site.

<https://afriqueemplois.com/conditions-utilisation>, read 2026-12-13 (`afriqueemplois.md`). No sum of money is named.

**Off by default (Q46).** Until the user writes `boards.afriqueemplois-sn.terms_acknowledged: true` in their own
`config.yml` (`shared/setup.md` 5j), nothing is sent and the scan report names the board as not read, with the clause.
With the line, it is read in the user's name. The refusal stands either way.

## Measured once, not run as an adapter

One Q56 read (pilote, 2026-12-20): `robots.txt` at about 18:06:4xZ, then `/sn` at 18:06:47Z. Nothing else was asked.
The adapter was built from that read, on invented fixtures in its form, with **no second read** (the regime of Ricebowl
and KarirJakarta). Its first real run is the user's.

- **Rules:** `*` allows `/` and disallows `/api/`, the login, register, password, profile and subscription paths, and
  `/talents/*/edit`; `Crawl-delay: 1` (3 s is ours, as for Emplois Burkina).
- **What `/sn` served:** «1102 offres». `#posts-container` holds fifteen `<article>` job cards, each linking
  `/sn/post/<id>`: a level badge, the title in `<h3>`, and beside the calendar icon a date in the coming weeks («08 janv.
  2027»), which is **a deadline, not a posting date**, or «Non spécifié» (3 of 15). **The «EXCLUSIF» cards (9 of 15) link
  their post too**, unlike Emplois Burkina in September. They are emitted, marked `exclusive`, and never opened. The other
  `<article>`s are users' reviews, with a name; they link no post and are never read.
- **Not read:** the five category pages `/sn/category/<n>` the front links. The adapter takes their addresses from the
  page and expects the front's template on them, as Emplois Burkina's had; a page that fails makes the run partial. The
  rest of the list is behind `/api/load-more`, refused in `robots.txt`, and never sent. No post page is read, so no
  description is carried.

So `list` emits the front's cards and those of the category pages, and prints the shortfall against «1102 offres».
