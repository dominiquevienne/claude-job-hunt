# Board — Jobs Gambia / Mimu's Jobs (`gambia.mimusjobs.com`, Gambia): **a partial browser recipe, the newest page only (#2723)** — on 2026-12-23 a fresh tab read `/` and `/jobs/` page 1 with no check and no block: «3,260 jobs available», 20 dated cards, 8 of them tenders. The deeper pager stays unread: on 2026-12-22 its page 163 showed a Cloudflare block to a real browser

<!-- verified: 2026-12-23 -->

<!-- hosts: gambia.mimusjobs.com -->
<!-- script: none -->
<!-- countries: GM -->
<!-- terms-read: no-clause · https://gambia.mimusjobs.com/terms-of-service/ · 2026-12-22 -->
<!-- content: measured · **a fresh tab, 2026-12-23 08:53:25–08:54:20Z: `/` (no check, «3,260 published jobs»), then 10 s later the page's own `/jobs/`: «3,260 jobs available», 20 cards dated Dec 10–22, 2026; 8 open with a tender prefix (SPN, ITB, RFP, EOI), 12 are vacancies. No challenge, no block. Page 1 only; nothing else was opened** · 2026-12-23 -->
<!-- content: indeterminate · **the list states «3,259 jobs available» (20 a page, a pager to 163); page 1 was read twice in a real tab (11:10Z after a check that lifted by itself, 11:11Z with none), 20 `/job/<slug>/` links; the pager's own link to page 163 showed «Attention Required! | Cloudflare — Sorry, you have been blocked» to the same browser at ~11:12Z; to our HTTP client `/` answers 403 ×2, a Cloudflare challenge** · 2026-12-22 -->
<!-- witness: stated — «3,260 jobs available»; the newest page only is read, so a run says «20 of 3,260», partial by design · 2026-12-23 -->
<!-- route: browser · 12 · 2026-12-23 -->

**What it is:** the Gambian subdomain of `mimusjobs.com`. Its own terms say it «provides job listings aggregated from
public sources». The list mixes vacancies (ministries, NAWEC, the British High Commission, Catholic Relief Services,
UNICEF, local firms) with tenders (RFP, ITB, EOI). Found on 2026-12-22 by a web search during the coverage pass on
Gambia. Issue #2723.

## What was measured, 2026-12-22

- **Rules** (`robots.txt`, 11:09:45Z, 200, 2 797 B, Cloudflare-managed): `ClaudeBot` is refused by name. `Claude-User`
  is not named and falls under `*`, which carries `Allow: /` (the 07.09 rule: a refusal naming ClaudeBot does not bind
  Claude-User). `Content-Signal: search=yes, ai-train=no, use=reference`, with nothing set for `ai-input`. No
  `Crawl-delay`.
- **Our HTTP client:** `/` gave 403 at 11:09:54Z and again at 11:10:04Z (5 547 and 5 546 B), a Cloudflare «Just a moment…»
  page. The two bodies differ only by the ray id, so this is a challenge to the client.
- **First tab (from ~11:10Z):** Cloudflare's «Vérification de sécurité en cours» lifted by itself within 8 s, with no
  click (Q75). The tab then read `/` («3,259 published jobs»), `/terms-of-service/` and `/jobs/`.
- **Terms** (`/terms-of-service/`, linked from `/`): nothing on robots, scraping, automated access or AI. Listing
  content «remains the property of its respective owners». `no-clause`.
- **Second tab (11:11:41–11:12:15Z):** `/jobs/` again, with no challenge: 20 distinct links `/job/<slug>/`. Then the
  pager's own link `/jobs/page/163/` showed **«Attention Required! | Cloudflare — Sorry, you have been blocked»**. I
  stopped (Q40): nothing clicked, the tab closed, no further request.

## Why the route was none on 2026-12-22

The block was shown to a real browser, so under Q40 we stop. Its cause is unknown: the path, the pace or the session.
An indeterminate is not probed (borne 3). A recipe shaped to stay under a block whose cause we don't know would come
too close to working around it (borne 2). (Pilote, 2026-12-22.)

**Remeasure on 2026-12-23 or a later day:** a fresh tab, `/` then `/jobs/` page 1 only, through the pause list.
- **If page 1 reads cleanly**, the route becomes a browser recipe limited to the newest page, partial and declared
  («20 of N» on every run), with the tenders (RFP/ITB/EOI) filtered out.
- **If the block shows on page 1**, the route stays `none`.

Not on the pause list: a block page is not a written refusal.

## Remeasured on 2026-12-23: page 1 is clean, so a partial recipe

A fresh tab, the two addresses through the pause list first (both free):
- `/` at 08:53:25Z: no check, no block. «3,260 published jobs».
- `/jobs/`, the page's own link, about 10 s later: «3,260 jobs available», 20 cards and a pager to 163. Every card is
  dated (Dec 10 to Dec 22, 2026). **8 of the 20 are tenders by their own prefix** («SPN:», «ITB», «RFP», «(RFP)»,
  «EOI», «(EOI)»); 12 are vacancies. Nothing else was opened, and the tab was closed.

So the route becomes the browser, **limited to the newest page and declared partial**. The pager is never followed:
its tail showed a block to a real browser, and its cause is still unknown.

## The recipe

0. **On by default** (`no-clause`). Both addresses go through the pause list first.
1. Open `https://gambia.mimusjobs.com/` in the user's browser. If a check lifts by itself, go on (Q75). If it asks for
   anything, or shows «Sorry, you have been blocked», stop: `checked_run.py browser mimusjobs-gm --listed 0 --antibot`.
2. Follow the page's own link to `/jobs/`. Read **page 1 only**, never a pager link. Each card is a link
   `/job/<slug>/` with, in this order: title, employer, place, maybe a salary, the date («Dec 22, 2026») and a kind.
   **The ledger key is `mimusjobs-gm:<slug>`.**
3. **Drop the tenders**: a title that opens with SPN, ITB, RFP or EOI, bare or in parentheses, is a tender, not a
   vacancy. Count them and say so.
4. `checked_run.py browser mimusjobs-gm --listed <vacancies> --title <first vacancy's title> --url <its address>
   --list-only`, saying «20 of <stated N>». The run is partial by design: an offer page is not opened, and the run says
   so.

**Never:** a pager link, «Log In», «Sign Up Free», the CV builder, the employer side, the Mindrift advert, or any URL
composed outside the page's own links.
