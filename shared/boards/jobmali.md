# Board measurement — jobmali.com (Mali): the name resolves, the host never answers — INDETERMINATE, and an indeterminate is not probed

<!-- verified: 2026-09-23 -->

<!-- hosts: jobmali.com, www.jobmali.com -->
<!-- script: none -->
<!-- countries: ML -->
<!-- content: indeterminate · the rules file timed out on every one of 12 attempts across 4 reads (apex and www, 14:00–14:17 UTC); no byte received, no status, no rule · 2026-09-11 -->
<!-- witness: none — no body was ever received: four reads of the rules file, twelve attempts, every one a timeout · 2026-09-11 -->
<!-- route: none · non faisable — « sort du faisable », décision du propriétaire du 16.12.2026 (Q64 « oui », relayée par le pilote), par OBJET et non par classe (§2 sexies) — `https://jobmali.com/` redirects to a domain reseller's page (`www.hugedomains.com/domain_profile.cfm?d=jobmali.com`), which served our client a Cloudflare check: the domain is for sale (measured 2026-12-16 01:29Z) · 2026-12-16 -->

**This card is a measurement and not an adapter, and the measurement is an
absence of answer, dated.** *`jobmali.com` was named in the Atlas's «twenty
hosts named and never asked» (#147); it had no card.* **Asked, it neither
refuses nor permits: it does not reply.**

## Step 1 — the name resolves, the rules file times out: 4 reads, 12 attempts, 0 bytes

```
1.1.1.1 / 8.8.8.8    jobmali.com        54.243.117.197  13.223.25.84   NOERROR    (both resolvers, both forms)
                     www.jobmali.com    13.223.25.84    54.243.117.197  NOERROR

bin/fetch-body.py https://jobmali.com/robots.txt        #1 14:00:29Z   3 attempts, all "timed out"   state unreachable
                                                         #2 14:05:58Z   3 attempts, all "timed out"
bin/fetch-body.py https://www.jobmali.com/robots.txt    #1 14:11:26Z   3 attempts, all "timed out"
                                                         #2 14:16:56Z   3 attempts, all "timed out"
```

**Four reads, twelve attempts, zero bytes.** *The guard's verdict is
`INDETERMINATE` — «an unknown, not a permission and not a refusal» — and it is
the same on the apex and on the `www`.* The addresses are Amazon's (AWS); what
listens there, if anything, did not say.

> **A timeout is neither a refusal nor a permission, and an INDETERMINATE is
> not probed** — no root, no listing, no TCP by hand: a request past the
> rules file that could not be read is the act the rule might forbid. *This is
> not family (1) (no 403, no body), not a challenge, not a written refusal; it
> is not on #222, whose members answer a browser. It is a measurement to
> redo.*

## What would settle it, and who

**The same two requests, on another day** — the rules file answering with a
body, or a status. *If it answers 403 with the 25-byte vendor default, it joins
#222; if it answers rules, step 1 resumes from them; if it times out again, the
date on this card moves and nothing else does.* **Nothing here says the board
is closed, and nothing says it is alive.**

## What this card does not say

Nothing about the board, its size or its markup — no byte was received. **And
nothing about the operator's intention — no rule was read.** *«Mali's
`jobmali.com` did not answer on 2026-09-11» is the sentence; «Mali has one
board fewer» is not.*

## 2026-09-13 — #283: a timeout on the rules file is an absence of rules; the transport timed out too

Since #283 (owner's decision of 2026-09-13: «toutes incapacité d'ouvrir
robots.txt doit aboutir à l'absence de règles») the three timeouts on
`/robots.txt` are `no-rules-timeout` — `allowed: True, certain: False` — and
the first transport request waits 10 s. Measured on 2026-09-13 (15:29–15:48 UTC): the
guard opened, `bin/fetch-body.py` waited its 10 s and asked for the root,
**and the root timed out as well** (`URLError: timed out`, 25 s). *The
INDETERMINATE moves from the rules file to the transport: nothing forbids,
and nothing answers. A measurement to redo, from another network or at
another hour; not a verdict.* `route:` is not declared — nothing was
served.

## Control of 2026-09-23 — still mute, and the silence is now dated twice

**2026-09-23, declared client, `bin/fetch-body.py`, twelve days after the first
reading: FOUR attempts, all timeouts** — `jobmali.com` at 15:33:41 and 15:59:09
UTC, `www.jobmali.com` twice, the surviving record attesting 15:50:32. Every one
ends the same way, and the tool says so before the request goes out:

```
[fetch-body] the rules file was not read (no-rules-timeout); waiting 10s before the first request
ERROR: https://jobmali.com/: URLError: <urlopen error timed out>
ERROR: https://www.jobmali.com/: URLError: <urlopen error timed out>
```

*The rules file times out, so under #283 there is no rule to obey — open,
`certain: False` — and then the transport times out too.* **No byte, no status,
nothing to fingerprint: there is not even a refusal to compare.**

**Two hosts, two dates, the same nothing.** The 2026-09-11 reading recorded
twelve timeouts across four reads; today's adds four more on the two hosts named
by the card.

> **Correction of a figure published earlier today.** The first version of this
> paragraph, and the comment on #773, gave «15:42:18 UTC» for `www`. That value
> was read from the provenance file **while the invocation writing it was still
> retrying**: the record that survives says **15:50:32**, and a second attempt on
> the apex followed at 15:59:09. *The fact is unchanged — the host answered
> nothing — and the timestamp was wrong.* **Two invocations writing to the same
> output path leave one provenance, and reading it mid-flight reads a state that
> will not survive.** The rule that follows: a time is published from the record
> as it stands when the tool has EXITED, never from the file while it is being
> written. *Twelve days apart, from the same network, an identical silence —
which is one observation more than «it was mute that afternoon», and still not
a verdict about the site.*

> **A host that never answers is not a host that refuses.** Nothing forbids and
> nothing responds; the measurement is to redo from another network or at
> another hour, and `route:` stays undeclared because nothing was served.

**#773 stays `blocked` with this date**, and what lifts it is unchanged: one
read that returns a status — any status, a refusal included, since a refusal is
a body and a body can be measured.

## Décision du propriétaire — sort du faisable

**Décision du propriétaire, 16.12.2026 (Q64) : « oui » — sort du faisable**, relayed by the pilot, on the
measurement of 2026-12-16 between 01:29:20 and 01:29:53Z by `bin/fetch-body.py` as Claude-User, two requests:
`robots.txt` 200, 26 B (`User-agent: *`, empty `Disallow`); `https://jobmali.com/` redirected to `https://www.hugedomains.com/domain_profile.cfm?d=jobmali.com`, which answered 403, 5 638 B, a Cloudflare «Just a moment…» check (nothing clicked, the reseller's page not read).
The `route: none` line carries the decision. It bears on this OBJECT, not on a class; a later measurement that finds a
job board served here reopens it. Issue #773 closes on it. The host leaves the outage report #1398.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: in a tab `jobmali.com` redirects to HugeDomains, which offers the domain for sale: the board is no longer there. Not read is not forbidden.
