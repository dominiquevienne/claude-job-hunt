# Board adapter — Internshala (`internshala.com`, India): jobs and internships — **`internshala.py` reads the first pages of its job list under Claude-User, the one name its rules open them to; 400 read against 6123 stated**

<!-- verified: 2026-12-23 -->

<!-- hosts: internshala.com -->
<!-- script: internshala.py -->
<!-- countries: IN -->
<!-- terms-read: permitted-in-writing · https://internshala.com/terms · 2026-12-23 -->
<!-- content: measured · **`internshala.py list`, 2026-12-23 17:54:11–17:54:30Z, exit 0, every request under Claude-User — 400 jobs read on 10 pages against 6123 stated**, stopped at `--pages 10`; all 400 with a salary range in INR · 2026-12-23 -->
<!-- witness: the list's own «6123 Jobs» (154 pages) · 2026-12-23 -->

**What it is:** Internshala (Scholiverse Educare Pvt Ltd, «SEPL») is India's internship and jobs board, much used by students and freshers. It was found by the IN coverage pass of 23.12 (issue #2848). **The host is attested** by a guide linking it (`factohr.com/job-portals-in-india`).

## The rules and the name we send

`robots.txt` (200, 2 344 B, 2026-12-23 17:50:21Z):
- `*` refuses `/*?*`, `/job/search/`, `/job/details/`, `/internship/…`, `/api/` and more.
- `ClaudeBot`, `Anthropic-AI`, `GPTBot` and other crawlers get `Disallow: /`, except `/about_us`, `/blog/` and `/competitions/`.
- **A group headed «#### Allowing user related AI Bots» names `ChatGPT-User`, `Perplexity-User` and `Claude-User` with `Allow: /`.**

Owner, Q41 (2026-12-10): the more permissive of our two names, and the request goes out under it. So the adapter sends **Claude-User** on every request and guards every URL for `claude-user`. If the answering group is no longer `claude-user`, nothing is sent.

## What the terms of use say

**Two texts of this publisher disagree.** The «Terms and Conditions» (`/terms`, read 2026-12-23 17:52:16Z) forbid it in two places:

> «You are expressly prohibited from using automated systems, software, bots, spiders, scripts, or manual processes to access, extract, scrape, crawl, data mine, reproduce, redistribute, or copy any content, information, or data from this Site […] for purposes including but not limited to, developing, training, fine-tuning, validating, or enhancing machine learning models, large language models (LLMs), artificial intelligence systems, generative AI tools, retrieval-augmented generation […] without obtaining prior written consent from SEPL»

> «(n) use data mining, scraping, or similar data extraction methods»

Allowed in writing: «#### Allowing user related AI Bots […] User-agent: Claude-User […] Allow: /»

**The reading:** the more permissive text applies, because it allows our user-driven name in words (owner, Q52; pilot's ruling of 2026-12-23 on #2848). The board is not off by default. **If that group goes, the terms apply again and the board is to be turned off** — the script already refuses to send when the rules no longer answer for `claude-user`. No sum of money is named.

## The route

- **`/jobs/`, then `/jobs/page-N/`.** The title states the count («6123 Jobs»), and the pager runs to 154 pages.
- Page 1 held 50 cards and page 2 held 40, five of them already on page 1, so cards are deduplicated by id.
- **The order is the site's own.** Fresh posts come first but are not sorted by date: the 400 read ran from «Few hours ago» to «3 weeks ago», mixed.
- **A card** has the title and `/job/detail/<slug>`, the employer, the places, the salary («₹ 2,90,000 - 4,00,000», a year), the experience, and its age.
- No job page is opened (its path is refused to `*`, and the card is enough). Internships are not read.

## The adapter

```
python3 skills/job-scan/scripts/internshala.py list [--pages N] [--limit N]
```

- **The first `--pages` (default 10)**, deduplicated. Every run sets what it read against the stated count.
- **The record:** id, address, title, employer, places, salary as printed with its range (INR, a year), experience, age as printed, country IN.
- **Exits:** 2 a page fails or changed; 6 a card without title, address or employer; 7 a refused rule or address, the Claude-User group gone, or `--pages` below 1; 8 unreadable rules.
