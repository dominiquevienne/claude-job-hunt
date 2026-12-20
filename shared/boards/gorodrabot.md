# Board measurement — Gorodrabot (`gorodrabot.ru`, Russia, a vacancy aggregator): **HTTP 429 on its own `robots.txt` on 2026-12-19, as on its root on 2026-12-08; terms unread, list unread**

<!-- verified: 2026-12-20 -->

<!-- hosts: gorodrabot.ru, gorodrabot.by -->
<!-- script: none -->
<!-- countries: RU -->
<!-- terms-read: unreadable · https://gorodrabot.ru/robots.txt · 2026-12-19 -->
<!-- content: indeterminate · **the Belarusian host `gorodrabot.by`, 2026-12-20 11:30:47Z: `/robots.txt` answers the same HTTP 429 (nginx, 162 B) to our first request; nothing more sent. `BY` is not in `countries:`, since that instance is not exercised** · 2026-12-20 -->
<!-- content: indeterminate · **`/robots.txt` answers HTTP 429 (nginx, 162 B, 2026-12-19 14:47:56Z), as `/` did on 2026-12-08; the terms and the list were not read** · 2026-12-19 -->
<!-- witness: none — nothing read · 2026-12-19 -->
<!-- route: none · 429 to our first request of the day; an indeterminate is not probed · 2026-12-19 -->

## What was read

- **2026-12-08**, recorded in `rabota-ru.md`: `/` answers 429 (162 B).
- **2026-12-19 14:47:56Z**, `code-europe`, declared client, `hote-libre` first: `/robots.txt` answers HTTP 429 (nginx, 162 B, md5 `7f44c769`). It was our first request to the host that day, so the 429 is not a rate we earned. The body was not kept.

**Not established.** Whether the 429 is aimed at our client or at everyone. Telling them apart would need the body fingerprinted twice, which here means probing an indeterminate, so it was not done. With the terms unread, no list may be fetched.

**What would lift it:** a reading of `/robots.txt` that answers 200. Then the terms from `/`, then the list.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12).

## The Belarusian host (2026-12-20)

`gorodrabot.by` is named by an ETF report on Belarusian job portals (2019–2020) as a vacancy aggregator, beside Belmeta.
On 2026-12-20 at 11:30:47Z, by `code`, through `hote-libre.py` then `fetch-body.py`, `/robots.txt` answered **HTTP 429
(nginx, 162 B)**. That was our first request to the host. It is the same answer `gorodrabot.ru` gives. It was not
probed, and the terms and the list were not read. **`BY` is not added to `countries:`**: the instance is not exercised.
