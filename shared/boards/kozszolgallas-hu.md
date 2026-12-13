# Board measurement — KÖZSZOLGÁLLÁS (`kozszolgallas.ksz.gov.hu`, Hungary): the public-service job portal — **its TLS chain ends in a 2025 root our certificate store does not hold; nothing read, never bypassed**

<!-- verified: 2026-12-09 -->

<!-- hosts: kozszolgallas.ksz.gov.hu -->
<!-- script: none -->
<!-- countries: HU -->
<!-- terms-read: no-clause · https://kozszolgallas.ksz.gov.hu/listarticlebycategory/Jogok · 2026-12-13 -->
<!-- content: indeterminate · **guard on `/`: `no-rules-tls`, 23:31 UTC; `bin/fetch-body.py`: `CERTIFICATE_VERIFY_FAILED`, «unable to get local issuer certificate». Handshake only, 23:47:04 UTC: 2 certificates sent, `*.ksz.gov.hu` and its issuer «e-Szigno RSA OV TLS CA 2025», itself issued by «e-Szigno RSA TLS Root CA 2025», a root absent from our store. No page read, no tab opened** · 2026-12-09 -->
<!-- witness: none — nothing was served · 2026-12-09 -->

**What it is:** Hungary's public-service job portal, defined by decree and run by the Személyügyi
Központ. A 2026 vacancy notice of the statistics office (KSH) names this address.

**Not the case of `empleate.md` (#104).** There, the server forgets an intermediate, and `_tls.py`
supplies it with verification intact. Here the intermediate is sent, and the **root** is the missing
part. Adding a root would widen what the plugin trusts. Whether browsers trust it was not measured.

**A written refusal was read there before.** The Hungary country page, in a reading it does not date,
quotes this host's robots.txt: 38 bytes, `Allow: /$` then `Disallow: /`, for everyone. It is reported
here, not re-measured: today the file cannot be read over verified TLS. So the missing root is not the only
obstacle. If the file still says that, only an `override_robots` set by the user would open the host.

**Ticket:** #2085 (adapter, blocked). Re-read on 2026-12-16.

**Never:** a bypassed certificate, the applicant's sign-in, the recruitment database.

## What the terms of use say

Read on 2026-12-13, in a tab (plain HTTP got no answer): the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

«Jogok és felhasználási feltételek» (rights and terms of use), Prime Minister's Office. «A KÖZSZOLGÁLLÁS oldalait bárki szabadon böngészheti» (anyone may browse the pages freely); the terms then govern the services behind registration. The only copyright clause concerns comments that users submit. No robot and no rule on reading or copying the adverts is named.
