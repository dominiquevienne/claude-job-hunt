# Board measurement — Find-Ish (`find-ish.gov.kg`, Kyrgyzstan): the second state job-search platform — **the server sends its own certificate without the intermediate, so our client cannot verify it**; no rules read, no list read; no adapter yet

<!-- verified: 2026-12-09 -->

<!-- hosts: find-ish.gov.kg -->
<!-- script: none -->
<!-- countries: KG -->
<!-- terms-read: unreadable · https://find-ish.gov.kg/ · 2026-12-19 -->
<!-- content: indeterminate · **a real browser tab opened `https://find-ish.gov.kg/` on 2026-12-09 at 06:09:30 UTC: HTTP 403, 363 B transferred, the page reads «Forbidden» and a «Transaction ID» — the browser verifies the chain (it fetches the missing intermediate) and is refused all the same, one load, no retry** — so adding the intermediate to our client would reach the same refusal; nothing of the board was seen; whether the refusal targets clients or everyone is not measured (bound 0: one tab, no second client to compare) · 2026-12-09 -->
<!-- content: indeterminate · **1 host: `find-ish.gov.kg` — `/robots.txt` and `/` both fail certificate verification («unable to get local issuer certificate»), one attempt each, 2026-12-09 03:52 UTC; `openssl s_client` shows a chain of 1: `CN=find-ish.gov.kg`, issued by «Sectigo Public Server Authentication CA DV R36», the intermediate not sent** — no page read, no count · 2026-12-09 -->
<!-- witness: none — nothing read past the handshake · 2026-12-09 -->

**Measured 2026-12-09 for Kyrgyzstan's second-adapter level; issue #1860.** The address is
the one Economist.kg printed on 2026-09-30, «Find-Ish.gov.kg», naming it alongside
Jumush.gov.kg as the two free state job-search platforms of the Ministry, in pilot mode since
22 July; nothing was composed.

**What failed, and what it is not.** The certificate names the host, and a public CA issued
it; the server leaves the intermediate out of the chain. A browser that fetches the missing
intermediate will verify it; our client does not, and **TLS is never bypassed**. This is
not a refusal and not a closure. The rules file could not be read: since #283 that is an
absence of rules, `certain: False`, and no `Crawl-delay` could be read.

**The tab, 2026-12-09 06:09 UTC:** the browser verified the chain and was answered HTTP 403, «Forbidden» with a transaction ID — so giving our client the intermediate would reach the same refusal, and is not worth a change to `_tls.CHAINS`. **What stayed open before it (#1860):** a tab at a later slot (bound 0: is the page served, what list
does it show, where does the list's data come from — read before the tab opens), or the
pilot's decision on giving our client the CA's published intermediate, which still verifies
the chain. Until then Kyrgyzstan is read by `lalafo_kg.py` and `diesel_elcat.py`; the first
state portal, `jumush-kg.md`, closed its connection again on 2026-12-09 03:51 UTC.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the certificate check failed for our client, and the tab showed «Forbidden». Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

One attempt by `code-europe`, `hote-libre` first, never asked again. The root's certificate could not be verified (`unable to get local issuer certificate`), 09:43:40Z. A certificate error is not passed over. Not read is not forbidden, and nothing is declared closed.
