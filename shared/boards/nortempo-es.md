# Board adapter — Nortempo (`empleo.nortempo.com`, Spain): the staffing network's public offers, through the search its own page runs — shipped as `nortempo.py`, with the key the page embeds read again on every run and never kept

<!-- verified: 2026-12-08 -->

<!-- hosts: empleo.nortempo.com, www.nortempo.com, nortempo.com -->
<!-- script: nortempo.py -->
<!-- countries: ES -->
<!-- terms-read: personal-use · https://nortempo.com/aviso-legal/ · 2026-12-12 -->
<!-- route: http -->
<!-- content: measured · **ADAPTER DELIVERED 2026-12-08 (#1025, owner's Q17): `nortempo.py jobs` at 12:54:20Z read 569 offers in one answer, 569 distinct `idOferta`, 569 emitted, 0 unreadable; posted 2026-07 → 2026-12 (303 in November, 136 in December); 5 with a contact withheld from the description; `ciudad` empty on all 569.** The search is the page's own call, `GET /candidatos/api/oferta/buscar?palabrasClave=&provincia=0&idioma=88`, with the `Ocp-Apim-Subscription-Key` its bundle embeds · 2026-12-08 -->
<!-- witness: none — the page states no total; 569 is what one answer served · 2026-12-08 -->

**The route, as the `route:` line stated it** (moved out of the line word for word, #2062 — the line now reads `http` alone, which the country pages can read):

OPEN — `empleo.nortempo.com/robots.txt` 200, `User-agent: *` with an EMPTY `Disallow:`; `allowed()` True, `certain: True` on `/search_offers/0/`, `/static/js/` and the exact search path; no `Crawl-delay`, so 2 s are ours · 2026-12-08

**Found by the Spain pass of #949 (2026-10-05, card `agencias-es.md`), whose route was
established on 2026-12-07 (#1025) and built on 2026-12-08 after the owner's decision.**

## The route is the page's own

`/search_offers/0/` is a React shell of 3 881 B. Its bundle `/static/js/main.<hash>.chunk.js`
(997 406 B on 2026-12-08) calls `"".concat(wa,"/api/oferta/buscar?palabrasClave=")…` with
`wa = window._env_.BASE_URL_CANDIDATOS`, which `/env-config.js` sets to
`https://empleo.nortempo.com/candidatos`. The page passes `provincia` from its URL (`0` is its
«all provinces») and `idioma` from its own mapping `Me("es") → 88`. With those values the
search answered 200, 1 980 996 B, a JSON list of 569 offers (12:52:42Z). An earlier attempt with
`provincia=` empty and `idioma=es` answered 400, naming both parameters: the values are read
from the bundle, never guessed.

## The key — owner's decision of 2026-12-08 (Q17)

**Décision du propriétaire, 08.12 (Q17) : « construit aussi pour la 17 »** (relayed verbatim by
the pilot, #1025). The search carries an `Ocp-Apim-Subscription-Key` header: an Azure API
Management key the bundle embeds as a 32-character literal and binds to the header set of its
ANONYMOUS search (that set has no `Authorization`; the other set, for a logged-in candidate,
does). **Checked before anything was built, 2026-12-08 12:4x–12:52Z**: the shell, `env-config.js`
and the bundle were served to the declared client with no cookie and no login, and the key is
in the bundle as served. The adapter:

- reads the key again from the public bundle on every run (four requests: shell,
  `env-config.js`, bundle, search);
- never writes it into the repository, a cache or a log, and never prints it — no message of
  the module names a header, and a test asserts the module source carries no 32-hex literal;
- stops (exit 6) if the bundle stops carrying the key or its language id, and treats a 401/403
  on the search as a refusal (exit 7): nothing is guessed.

## What is carried, and what is not

Title, occupation (`puesto.nombre`), sector, posting date, the plain-text description through
the e-mail and telephone scrub (3 of 569 carried an e-mail), `url` = the page's route
`/offer/<idOferta>`. `ciudad` was empty on all 569; the province and locality are numeric ids
whose names no anonymous endpoint of the bundle serves, so they are not carried and not guessed.

## What the terms of use say

Read on 2026-12-12, in a tab (HTTP answered 403 to this project): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

> «Queda prohibida cualquier reproducción, adaptación, modificación o comunicación pública de la totalidad o parte de los contenidos de la Web, efectuada de cualquier forma o por cualquier medio, mecánico, manual u otro, sin la autorización expresa»

In English: any reproduction, adaptation, change or communication to the public of all or part of the contents, in any form
and by any means, mechanical, manual or other, is forbidden without express permission. It is the usual clause on
intellectual property. **Why it is not a refusal:** «mecánico, manual u otro» names ways of reproducing the contents, not of
reading them, and no robot is named; where a text can be read both ways, the more permissive reading applies (owner, Q52,
2026-12-11). **The reading applied:** one person, their own search, nothing published. The «Condiciones de uso» page
(<https://nortempo.com/condiciones-de-uso/>) is about comments and holds no such clause.
