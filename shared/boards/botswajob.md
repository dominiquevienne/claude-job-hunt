# Board adapter — BotswaJob (`www.botswajob.com`, Botswana): the country's node of the AfricaTalents network, the English template — `africatalents.py --host bw`, **«118 Job ads found» on `/job-vacancies-search-botswana`**, 25 a page; off by default, its terms forbid bots

<!-- verified: 2026-12-26 -->

<!-- hosts: www.botswajob.com, botswajob.com -->
<!-- script: africatalents.py -->
<!-- countries: BW -->
<!-- terms-read: forbids-automation · https://www.botswajob.com/terms-conditions-use · 2026-12-25 -->
<!-- content: measured · **`bin/fetch-body.py` as Claude-User, one read of the first list page: `https://www.botswajob.com/job-vacancies-search-botswana` 200, 143 805 B, md5 f8e65a3a7b7b, `server: cloudflare`, 2026-12-26 08:05:13Z, at the host's `Crawl-delay: 10`; 25 cards, each read in full by `africatalents.py`'s patterns (title, recruiter, date, education, experience, contract, region; key skills on 24).** At 02:51:06Z the same night the same address had timed out (30 s) · 2026-12-26 -->
<!-- witness: the list states «118 Job ads found» · 2026-12-26 -->
<!-- terms: forbids-automation · § 3 «Conduct Rules» · 2026-12-25 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 «Conduct Rules»:

> «Not to use bots or alike»

Scope: the same list also says «Do not use the services of the Site for commercial purposes».

<https://www.botswajob.com/terms-conditions-use>, read 2026-12-25 (the link taken from `/terms-conditions-sale`). No directive
of `robots.txt` repeats it, so `allowed()` cannot see it. The publisher named there is AFRICAWORK HOLDING, LTD.

**Off by default.** Until the user writes `boards.botswajob.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `africatalents.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads in the user's name. The refusal stands either way.

## The rules (#2933, 2026-12-25 17:15:38Z)

`robots.txt` 200, 2 676 B: the AfricaWork network's file — `ClaudeBot` refused by name, `*` open, `Crawl-delay: 10`. `Claude-User`
falls under `*` (owner, 2026-09-07), and the 10 s are honoured by `Pace`.

## Added to `africatalents.py` 2026-12-26 (#2933)

**A node joins the table when it is exercised over HTTP, never by analogy** (`emploi-cf.md`). This one served its first list page on
2026-12-26 08:05:13Z, after a timeout at 02:51Z: one success, dated, not a claim that it serves steadily. The English template is
`ethiopiawork.md`'s: «Education level», «Experience level», «Proposed contract», «Region of», «Key Skills»; the address
`/job-vacancies-botswana/<slug>-<id>`, the id the ledger key. Botswana's fixed lines have seven digits, so the description excerpt's
telephone scrub withholds from seven digits on this node (eight elsewhere). **No live run of the adapter yet**: the count read against
the stated 118 belongs to the first run a user acknowledges.

Not to be confused with `jobsbotswana.md` (`jobsbotswana.co.bw`, another publisher).
