# Board measurement — BueloJobs (`buelojobs.com`, Guinea-Bissau): the host serves the certificate of `autoconfig.buelojobs.com`, a hostname mismatch every client refuses (#1809)

<!-- verified: 2026-12-18 -->

<!-- hosts: buelojobs.com -->
<!-- script: none -->
<!-- countries: GW -->
<!-- terms-read: unreadable · https://buelojobs.com/ · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-18 16:50:30 UTC: `https://buelojobs.com/` fails TLS, «Hostname mismatch, certificate is not valid for 'buelojobs.com'», as on 2026-12-08 and 2026-12-10; verification is never weakened** · 2026-12-18 -->
<!-- content: indeterminate · **2 reads, 2 TLS failures**: `/robots.txt` and `/` at 17:46:54Z and 17:47:03Z — «Hostname mismatch, certificate is not valid for 'buelojobs.com'»; the certificate served is `CN=autoconfig.buelojobs.com`. The same fault was recorded on 2026-09-13 (#421). The rules could not be read and nothing was exchanged past the handshake · 2026-12-08 -->
<!-- witness: none read — no answer came past the TLS handshake · 2026-12-08 -->

**The terms**, 2026-12-10: not readable. `robots.txt`, answered over plain HTTP at 20:37:05Z (200, 171 bytes), refuses nothing; every page is on HTTPS, where the certificate still names another host (20:36Z). Verification is never weakened.

**What this is not:** a missing intermediate, which `_tls` can complete with verification
intact (#104). Here the certificate names another host. Every client, browsers included,
refuses it, and verification is never weakened to get past it.

**What would unblock it:** a certificate for `buelojobs.com`. The host is re-measured on the
next coverage pass of Guinea-Bissau.
