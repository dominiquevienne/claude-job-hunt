# Board measurement — Kıbrısta İlan (`www.kibristailan.com`, Northern Cyprus): «KKTC'nin İş İlanları Sitesi» — a classifieds site whose jobs section (`/29220/is-ilanlari`) answers 403 «Just a moment...» (5 743 B, a moving fingerprint — the Cloudflare challenge family) to the declared client on 2026-09-18; a challenge is consigned, never defeated (borne 2); rules unreadable (`certain: False`); no adapter yet

<!-- verified: 2026-12-10 -->

<!-- hosts: www.kibristailan.com -->
<!-- script: none -->
<!-- countries: CYN -->
<!-- terms-read: unreadable · https://www.kibristailan.com/ · 2026-12-10 -->
<!-- content: indeterminate · **one tab `navigate` on 2026-12-10 at 07:22:49 UTC showed a challenge at first look («Un instant…», Cloudflare). It was still there 4 s later: stopped there, nothing clicked, no content used, no route** · 2026-12-10 -->
<!-- content: measured · **`/29220/is-ilanlari` answers 403 on two reads (07:21:09–07:21:10 UTC; 5 743 B, md5 bb29acf238d8 / 724b65913a91 — the body moves, title «Just a moment...», the Cloudflare JavaScript challenge); nothing of the list read; `_robots.allowed` → open, `certain: False` (the rules file did not answer as one)** · 2026-09-18 -->
<!-- witness: none — a challenge page was served, not the list · 2026-09-18 -->

**The terms were not read**, 2026-12-10 at 18:52Z: 403 to our client; in a tab, a Cloudflare challenge. Nothing was clicked. Read them before any script.

**Found by the Northern Cyprus search of #606 (a country never searched),
measured 2026-09-18 07:20–07:22 UTC by the declared client, the guard on the
exact path first, `bin/fetch-body.py`, two reads.** The method is written
on #606: two searches in Turkish naming the Labour Department and the
private boards, no composed host names. *A measurement, not an adapter.*

```
_robots.allowed('www.kibristailan.com', '/29220/is-ilanlari')   open, certain False
GET https://www.kibristailan.com/29220/is-ilanlari   403 ×2 — «Just a moment...», 5 743 B, fingerprint moving
```

**A challenge shown to the client is consigned, not defeated, and nobody is asked to defeat it (borne 2).** A tab is served or not — a browser route is the measurement to make; the classifieds section may also hold many non-job listings (the `29220` category is the jobs one).

**Q40, decided.** The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.
This tab showed one (2026-12-10). A later dated re-read may differ.
