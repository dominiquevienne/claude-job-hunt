# Board adapter — Emploi.bi (`www.emploi.bi`, Burundi): the country's node of the AfricaTalents network, the French template — `africatalents.py --host bi`, **«75 Offres d'emploi trouvées» on `/recherche-jobs-burundi`**, 25 a page; off by default, its terms forbid robot software

<!-- verified: 2026-12-26 -->

<!-- hosts: www.emploi.bi, emploi.bi -->
<!-- script: africatalents.py -->
<!-- countries: BI -->
<!-- terms-read: forbids-automation · https://www.emploi.bi/conditions-generales-utilisation · 2026-12-25 -->
<!-- content: measured · **`bin/fetch-body.py` as Claude-User, one read of the first list page: `https://www.emploi.bi/recherche-jobs-burundi` 200, 141 163 B, md5 2582fae96585, `server: cloudflare`, 2026-12-26 08:05:35Z, at the host's `Crawl-delay: 10`; 25 cards, each read in full by `africatalents.py`'s patterns (title, recruiter, date, education, experience, contract, region, key skills).** At 02:51:38Z the same night the same address had answered 503 (1 493 B) · 2026-12-26 -->
<!-- witness: the list states «75 Offres d'emploi trouvées» · 2026-12-26 -->
<!-- terms: forbids-automation · § 3 «Code de bonne conduite» · 2026-12-25 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 «Code de bonne conduite»:

> «ne pas recourir à l’utilisation de logiciels robot ou similaires»

In English: not to resort to robot software or the like.

Scope: the same list also says «ne pas utiliser les services du Site à des fins commerciales».

<https://www.emploi.bi/conditions-generales-utilisation>, read 2026-12-25 (the link «Conditions Générales d'Utilisation» taken from
the home page's footer). No directive of `robots.txt` repeats it, so `allowed()` cannot see it. The publisher named there is
AFRICAWORK MAROC, SARL.

**Off by default.** Until the user writes `boards.emploi-bi.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `africatalents.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads in the user's name. The refusal stands either way.

## The rules (#2950, 2026-12-25 17:19:51Z)

`robots.txt` 200, 2 676 B: the AfricaWork network's file — `ClaudeBot` refused by name, `*` open, `Crawl-delay: 10`. `Claude-User`
falls under `*` (owner, 2026-09-07), and the 10 s are honoured by `Pace`.

## Added to `africatalents.py` 2026-12-26 (#2950)

**A node joins the table when it is exercised over HTTP, never by analogy** (`emploi-cf.md`). This one served its first list page on
2026-12-26 08:05:35Z, after a 503 at 02:51Z: one success, dated, not a claim that it serves steadily. The French template is
`emploi-cf.md`'s; the address `/offre-emploi-burundi/<slug>-<id>`, the id the ledger key. Burundi's numbers have eight digits, the
adapter's default for the telephone scrub. **No live run of the adapter yet**: the count read against the stated 75 belongs to the first
run a user acknowledges.

Burundi's other boards: `burundijobs.md`, `goafricaonline-bi.md`.
