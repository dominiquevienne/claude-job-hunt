# Board measurement — Агенция по заетостта (`www.az.government.bg`, Bulgaria): the national Employment Agency — **its vacancy search («е-Трудова борса», `/bg/ejobs/view_trl/`) demands an image CAPTCHA («Код за сигурност», required) before any list is served**: consigned, never defeated (bound 2); the TLS floor (a 1 024-bit DH key) is lifted by the owner's decision of 2026-12-08 for this host, and it is not what blocks; no adapter

<!-- verified: 2026-12-08 -->

<!-- hosts: www.az.government.bg, az.government.bg -->
<!-- script: none -->
<!-- countries: BG -->
<!-- terms-read: unreadable · https://www.az.government.bg/ · 2026-12-10 -->
<!-- content: indeterminate · **2026-12-08 11:33–11:35 UTC, with the security level lowered to 1 for this host only (the owner's decision; DH 1 024 bits, DHE-RSA-AES256-GCM-SHA384, TLS 1.2, the certificate and the host name verified): rules 200 (266 B, `*` refuses `/apps/`, `/web/`, `/work/`…, no sitemap); `/bg/ejobs/` 200 (52 525 B), no list in it (its «Свободни работни места в момента: 4539» sits inside an HTML comment); `/bg/ejobs/view_trl/` 200 (1 592 510 B), the job-seekers' search form, GET `/bg/ejobs/search_trl/` — whose required field «Код за сигурност» is an image CAPTCHA (`/bg/pages/get_captcha/`). The form was never submitted** · 2026-12-08 -->
<!-- content: indeterminate · **`https://www.az.government.bg/`: `URLError [SSL: DH_KEY_TOO_SMALL] dh key too small` on two reads by the declared client (06:44 UTC); no rules read (`certain: False`). The same URL answers HTTP 200 to curl (LibreSSL), status only, no body kept — so the site is up and it is our TLS floor that refuses its key exchange** · 2026-12-07 -->
<!-- witness: none read · 2026-12-07 -->

**The terms**, 2026-12-10: not read. The list asks for an image CAPTCHA, measured on 2026-12-08, so the board has no route whatever its terms say; no page was opened for them.

## Measured 2026-12-08 (#1479) — the TLS floor lifted, and a CAPTCHA behind it

**Decision of the owner, 2026-12-08, word for word (Q18): «oui, abaisse la sécu
juste pour ce site».** The server's Diffie-Hellman key is 1 024 bits (`openssl
s_client`: `Peer Temp Key: DH, 1024 bits`); OpenSSL's default level 2 refuses it,
level 1 accepts it. With the level lowered for `www.az.government.bg` alone —
certificate and host name still verified — the site reads:

```
/robots.txt              200   266 B   * refuses /apps/ /cache/ /web/ /work/ /admin/ …
/bg/ejobs/               200   52 525 B   no list; «…в момента: 4539» is in an HTML comment
/bg/ejobs/view_trl/      200   1 592 510 B   the job-seekers' search form
   → GET /bg/ejobs/search_trl/   region, municipality, occupation, education…
     + «Код за сигурност» *  (required) = <img src="/bg/pages/get_captcha/">
/bg/ejobs/view_prl/      200   the EMPLOYERS' form (POST prl_list/) — a search of
                               job seekers, i.e. CVs: never ours
```

- **Bound 2.** The vacancy search demands an image CAPTCHA. It is recorded and
  never defeated; the form was not submitted, with or without a code.
- In a real browser tab, `/bg/ejobs/` makes no call of its own: no list loads
  without the form. The page's scripts live under `/web/`, which the rules refuse;
  they were not fetched.
- **So the lowered TLS floor is NOT what blocks.** It is kept out of the code
  until a route exists that needs it: an exception with no reader is only risk.
**Found by the Bulgaria search of #1364 (a country never searched) — the
hosts the country page already named first, then a search — measured
2026-12-07 06:44–06:46 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads.** The method is written on #1364; no
composed host names. *A measurement, not an adapter.*

```
GET https://www.az.government.bg/   SSL: DH_KEY_TOO_SMALL ×2 (declared client)
curl -A '…Claude-User…' (status only)   200
```

**Neither a refusal nor a closure: our client declines a weak key exchange.**
Whether to lower that floor for one public host is a decision, not a
workaround to take silently.
