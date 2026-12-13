# Board measurement — Afrique Emplois (`afriqueemplois.com`): the sitemap host of the francophone network measured in September — on 2026-09-20 its root serves Emplois Burkina's own front («Emplois Burkina Faso — Offres d'emploi à Ouagadougou», canonical `https://emploisburkina.bf/`, «2420 offres»): a mirror of a board already carded and scripted (`emploisburkina.md`, `emploisburkina.py`), not a board of its own; out of every country's denominators

<!-- verified: 2026-09-20 -->

<!-- hosts: afriqueemplois.com -->
<!-- script: none -->
<!-- countries: BF -->
<!-- terms-read: forbids-automation · https://afriqueemplois.com/conditions-utilisation · 2026-12-13 -->
<!-- terms: forbids-automation · § 4.2: automated systems · 2026-12-13 -->
<!-- content: out-of-domain · **the root (200, 318 846 / 319 246 B, md5 26f38436a0a1 / 299857728df9 — a rendered element moves) is titled «Emplois Burkina Faso - Offres d'emploi à Ouagadougou et partout au Burkina | Emplois Burkina», carries `<link rel="canonical" href="https://emploisburkina.bf/">` and `og:url` the same, states «2420 offres» (Emplois Burkina stated 2305 on 2026-09-09), and links the network's sister fronts (`emploiivoire.ci`, `emploisbenin.bj`, `emploisenegal.sn`, `bfemplois.e-faso.com`); no JobPosting; `_robots.allowed('afriqueemplois.com','/')` → open, certain** · 2026-09-20 -->
<!-- witness: the mirrored front's own «2420 offres» — Emplois Burkina's count, on this host · 2026-09-20 -->

**Named in the Atlas inventory of 2026-09-04 (#147), never carded; measured
for #769 on 2026-09-20 12:28–12:29 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** *A measurement, not an
adapter.*

**Not a board of its own**: the domain that hosts the network's sitemaps (`sitemap-jobs.xml`, `sitemap-jobs-BF.xml` — `emploisburkina.md` reads them there) serves, at its root, the Burkina facade with its canonical pointing at `emploisburkina.bf`. The Togo, Mali, Cameroon and Benin facades named on #769 are the network's other nodes (`emploisbenin.bj` is linked here; the others are their own hosts, measured or not on their own cards) — this host adds no board to any of them. Out of the denominators; the count it shows belongs to Emplois Burkina's card.

```
_robots.allowed('afriqueemplois.com', '/')   open
GET https://afriqueemplois.com/   200 ×2 — Emplois Burkina's front, canonical emploisburkina.bf, «2420 offres»
```

## Refused in writing by the publisher

The publisher refuses automated access in its «Conditions d’utilisation» (E-Faso), § 4.2 «Usages interdits»:

> «Utiliser des systèmes automatisés pour accéder au Site»

In English: using automated systems to access the Site.

<https://afriqueemplois.com/conditions-utilisation>, read 2026-12-13 by `bin/fetch-body.py`. No sum of money is named.

The same list forbids to «Collecter les données d'autres utilisateurs sans autorisation».

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.afriqueemplois.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).
