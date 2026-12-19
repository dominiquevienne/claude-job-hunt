# Board measurement — Работа России (`trudvsem.ru`, Russia's State employment portal): **refused to every client outside Russia — HTTP 460 from QRATOR on its own `robots.txt` on 2026-12-19, as on 2026-12-08; no route from here**

<!-- verified: 2026-12-19 -->

<!-- hosts: trudvsem.ru, opendata.trudvsem.ru -->
<!-- script: none -->
<!-- countries: RU -->
<!-- terms-read: unreadable · https://trudvsem.ru/robots.txt · 2026-12-19 -->
<!-- content: indeterminate · **`/robots.txt` answers HTTP 460 (QRATOR, 55 898 B, 2026-12-19 14:47:55Z); the refusal page measured on 2026-12-08 says the portal is not viewable outside the Russian Federation** · 2026-12-19 -->
<!-- witness: none — nothing read · 2026-12-19 -->
<!-- route: none · refused by geography to every client outside Russia, not to ours; the browser runs from the same place · 2026-12-19 -->

## What was read

- **2026-12-08**, recorded in `rabota-ru.md`: HTTP 460 by QRATOR, «Портал недоступен для просмотра за пределами Российской Федерации». The refusal is by geography, not aimed at our client. `opendata.trudvsem.ru` refuses `/` to `*` in writing.
- **2026-12-19 14:47:55Z**, `code-europe`, declared client, `hote-libre` first: `/robots.txt` answers HTTP 460 (QRATOR, 55 898 B, md5 `a4a1ce4d`). The body was not kept. A missed reading of the rules is an absence of rules (`certain: False`), but nothing else is reachable.

**Why no tab.** The refusal names a geography, not a client. Chrome runs on the same machine, outside Russia, so a tab would meet the same wall. Nothing was opened.

**What would lift it:** a client inside Russia. That is out of this plugin's reach, so this is a public employment service that does not answer us (the class validated by the owner on 18.09). Its `adapter` issue carries `blocked`.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12).
