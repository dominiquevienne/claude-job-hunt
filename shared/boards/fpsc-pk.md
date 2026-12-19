# Board measurement — Federal Public Service Commission (`www.fpsc.gov.pk`, Pakistan, federal civil-service recruitment): **TLS refused by our client on 2026-12-19 — the certificate chain does not verify; nothing read**

<!-- verified: 2026-12-19 -->

<!-- hosts: www.fpsc.gov.pk -->
<!-- script: none -->
<!-- countries: PK -->
<!-- terms-read: unreadable · https://www.fpsc.gov.pk/ · 2026-12-19 -->
<!-- content: indeterminate · **`bin/fetch-body.py https://www.fpsc.gov.pk/robots.txt`, 2026-12-19 14:5xZ: no answer, `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`; nothing else was requested** · 2026-12-19 -->
<!-- witness: none — nothing was read · 2026-12-19 -->

**What it is.** The FPSC runs recruitment to the federal civil service. The press names it as the source of the federal advertisements, for example «Phase-3/2026», some 524 posts, closing on 2026-08-31. Its address is from a search, not composed.

**What was read**, 2026-12-19, `code-europe`, declared client, `hote-libre` first: `/robots.txt` gave no answer, `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`.
- A missed reading of the rules is an absence of rules (`certain: False`). But every other request to this host would meet the same refusal, so nothing else was requested.
- **Not established**: whether the server omits its intermediate certificate, or whether its chain is one our CA store does not hold. Our client does not lower its verification.

**What would lift it:** a certificate chain that verifies. Then the terms from `/`, then the advertisements.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12). The provincial commissions (Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan) each run their own site: `ppsc-pk.md` for Punjab.
