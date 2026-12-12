# Board adapter — bdjobs.com (`www.bdjobs.com`, Bangladesh): the first national board — **its rules close `*` with `Disallow: /`; `bdjobs.py` requests nothing without the user's own key, and has never been run by this project**

<!-- verified: 2026-12-10 -->

<!-- hosts: bdjobs.com, www.bdjobs.com, jobs.bdjobs.com, api.bdjobs.com -->
<!-- script: bdjobs.py -->
<!-- countries: BD -->
<!-- content: indeterminate · **`/robots.txt` on the three site hosts (2026-12-08 18:53–18:54 UTC, the apex again on 2026-12-10): a `*` group closed by `Disallow: /`, and groups of their own for Googlebot, Mediapartners-Google, Slurp, Bingbot, GA Checker, Screaming Frog SEO Spider, Pigafetta, LinkedInBot, facebookexternalhit and Facebot. Neither ClaudeBot nor Claude-User is named: `allowed` False, certain, `host-closed`. `api.bdjobs.com/robots.txt` answers 404 (2026-12-10). Nothing else was requested** · 2026-12-10 -->
<!-- witness: none — no list was read · 2026-12-10 -->
<!-- route: http -->

**The rule binds every route, a tab included.** The only way in is the key below, set by the user. The owner
confirmed on 2026-12-10 that the user may cross the refusal, after a disclaimer (#1816, `shared/setup.md` 5h).

```yaml
boards:
  bdjobs:
    enabled: true
    override_robots: true    # the user's line, in the user's name — absent or false → skipped, with the reason
```

**The data host has no rules file, and that is not read as a permission.** The list comes from
`api.bdjobs.com`, the same publisher's host. The publisher wrote «no» on its site, so the script asks the
site's rules first and needs the key for the API too.

**Without the key** it sends nothing to the board, exits 7, quotes the rule and names the key. **With it**,
each run says what it crosses and whose address may be blocked.

```
bdjobs.py list                        # 4 pages of 50, a declared sample, 5 s between requests
bdjobs.py list --keyword accountant   # one search
bdjobs.py list --full                 # every page the list states
```

## Never run against the site: what rests on others

No page and no API address was requested to write the adapter. Its shape comes from a public program,
`speedyapply/JobSpy` (`jobspy/bdjobs`), read on 2026-12-10: the address, 50 jobs a page, the page count
(`common.totalpages`) and the fields id, title, employer, place, type, salary, vacancies, experience and
date of publication.

**The first real run is the first check.** An answer without that shape stops the run and says so. It is
never reported as an empty board.

**No closing date.** That program names none, so `closes` is null and a job is emitted only when published at
most 60 days ago (`--max-age N`). A job that closed earlier can therefore be emitted. The run prints the
names of the keys it does not know: if one is the deadline, the adapter should use it.

**The country** is BD when the place names Bangladesh or one of its districts, else null. `openings` is the
board's own number of vacancies, never a multiplier.

**Not established:** the order of the list, the total number of jobs, and whether the host answers our client.

**One refusal ends the run:** any HTTP code but 200, and any anti-bot challenge. No retry, no tab.

**Never:** the detail route, which carries an e-mail to apply to; an account; an application. E-mails and
telephones are withheld from the emitted fields; a person's name in a title would pass.

**The country's public service:** no live portal was found on 2026-12-08. The national job portal funded by
the World Bank is a project and the «Employment Exchange Center» an announcement: no host, so no card.

## The terms of use have not been read

Not read (2026-12-12, #2273), one attempt: Its `robots.txt` is `User-agent: * / Disallow: /`, which binds every route, a tab included; the page that would link the
terms was not opened. Not read is not forbidden.
