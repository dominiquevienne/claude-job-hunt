# Board measurement — Shërbimi Kombëtar i Punësimit (`puna.gov.al`, Albania): the public employment service's portal — **our client gets an Incapsula challenge (212 B, the same twice) on the root AND on the rules file**; no list read; no adapter

<!-- verified: 2026-12-08 -->

<!-- hosts: puna.gov.al -->
<!-- script: none -->
<!-- countries: AL -->
<!-- terms-read: no-clause · https://www.puna.gov.al/bazaLigjore · 2026-12-19 -->
<!-- content: indeterminate · **1 host: `puna.gov.al/` 200 with a 212-byte Incapsula challenge ×2 (`_Incapsula_Resource`, «noindex,nofollow», md5 185dd5ec503c identical) at 23:33:41 and 23:33:45 UTC, and `/robots.txt` the same 212 B at 23:33:34 UTC** — no list read, no count · 2026-12-08 -->
<!-- witness: none — no page of the service was served to our client · 2026-12-08 -->

**Measured 2026-12-08 23:33:34–23:33:45 UTC, first in the order for Albania's
second-adapter level; issue #1853.** The address comes from press reports naming the
National Employment and Skills Agency's portal (none composed). The rules file is served
as the challenge page: no rules were read — since #283 an absence of rules, `certain:
False`; the file sets no `Crawl-delay` we could read.

The challenge is a **200** carrying Incapsula's script, the same 212 bytes twice: an
antirobot aimed at the client. **It is recorded, never defeated.** Whether a tab is served
(bound 0) has not been measured; that is a later slot, one tab. Until then Albania is read
by `albaniajobs.py`, `punajuaj.py` (#1853) and EURES.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the home page holds 11 characters without a browser, and the tab showed an empty page. Not read is not forbidden.

## Terms of use

*Read 2026-12-19 for #2273.* Over HTTP the root served an Incapsula interstitial (212 B, 09:32:34Z), which we do not work around. A tab (Q40) showed the site with no challenge, and its footer links «Kushtet e përdorimit» (terms of use) to `/bazaLigjore`. That page, read in the tab on 2026-12-19, is the agency's legal basis: a list of laws, decisions and regulations under which it works. **It holds no clause on the use of the site**: nothing names robots, scraping, copying or personal use, nothing about AI, no sum.
