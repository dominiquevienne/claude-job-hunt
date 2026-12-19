# Board measurement — 108.jobs (`108.jobs`, Laos): «the No.1 job site in Laos» — **a browser recipe (#652): on 2026-12-19 a real tab, no challenge shown, the site states 174 open adverts and scrolling shows 168 distinct `/job_detail/<id>` cards with their posting and closing dates**; our client gets a Vercel checkpoint (429), so the route is the browser

<!-- verified: 2026-12-19 -->

<!-- hosts: 108.jobs -->
<!-- script: none -->
<!-- countries: LA -->
<!-- terms-read: personal-use · https://108.jobs/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-19 08:33:32–08:34:56 UTC (`date -u` before, the page's clock after), the recipe below followed: `checked_run.py tab 108-jobs` 0, `/job-search` served `navigate` 200 with no challenge, «ທັງໝົດ: 174» stated, scrolling showed 43, 71, 99, 127, 154, then 168 distinct `/job_detail/<id>` cards, stable three times; 168 of 168 with a posting and a closing date, none closed, 24 closing that day; 8 tenders (`/bidding/<id>`) among them, kept apart; 174 stated against 168 shown, the 6 not explained** · 2026-12-19 -->
<!-- content: measured · **a real tab, 2026-12-10: `/` served at 07:26:16 UTC with no challenge shown; `/job-search`, the page's own link, states 165 open adverts and reveals them by scrolling: 31, 58, 86, 112, 140, then 165 distinct `/job_detail/<id>` links, stable over three more scrolls (07:29:36 UTC).** No closing date shown is in the past · 2026-12-10 -->
<!-- content: indeterminate · **the root answers HTTP 429, 32 231 then 32 217 B, md5 bb5ddad0fd73 / 94e111df66dd — a «Vercel Security Checkpoint» page (Vercel's attack-challenge mode: a browser executes a script before the site is served) — under the declared identity, twice; the rules file answers the same, so no rule could be read (absence of rules, `certain: False`, #283); nothing of the board was read** · 2026-09-17 -->
<!-- witness: none — nothing was served · 2026-09-17 -->
<!-- route: browser · 168 · 2026-12-19 -->

**The terms**, read on 2026-12-10 at 18:42Z: «Users may not reproduce or redistribute any part of the platform without permission.». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

**The list’s source**, a tab, 2026-12-10 at 19:18Z and 20:25Z, no challenge shown: `/job-search` fills itself by scrolling, 15 rows at a time, and states 161 open rows. **Tenders are in that list too** (3 of 45 rows read): count them apart. The site serves our client a challenge (429), so **the tab stays the route**.

**Found by the Laos search of #602 (a country never searched), measured
2026-09-17 13:49–13:51 UTC by the declared client, the guard on the exact path
first, `bin/fetch-body.py`, two reads, two public resolvers on a DNS
negative.** The method is written on #602: one search naming the country's
boards and agencies (the UN aggregators left aside), no composed host
names. *A measurement, not an adapter.*

```
GET https://108.jobs/robots.txt   429, the checkpoint page — no rules readable
GET https://108.jobs/             429, 32 231 B, md5 bb5ddad0fd73 ; 429, 32 217 B, md5 94e111df66dd — «Vercel Security Checkpoint»
```

**A challenge, the `revolico` / `mabumbe` class**: the fingerprint moves at
near-constant size and the page asks a browser to run a script. The plugin
neither defeats it nor asks the user to (borne 2). *Whether a real browser
is served past it without a click is a browser-time question* — Revolico
and Mabumbe were, on 2026-09-14; the browser was not connected on this day.
INDÉTERMINÉ; the issue says what blocks.

## The tab of 2026-12-10

The owner answered Q40 on 2026-12-10 («40: oui»): when our client is challenged, the browser route is allowed if the tab displays **without a visible challenge**; if the tab shows one, stop and click nothing.

**The recipe.** Open `/`, follow «ຄົ້ນຫາວຽກ» (`/job-search`), bring the last advert into view until the
count stops, about 2.5 s apart. Each card shows its publication and closing dates (`10/Dec/2026 - 25/Dec/2026`).

**Kept apart, never read as adverts:** the tenders (`/bidding`) and the posts taken from social networks
(`/facebook-search`). Profiles (`/profile`) are never opened.

## The recipe a sweep follows (#652, 2026-12-19)

**Exercised once on 2026-12-19 by `code-europe`**, under Q40 (the owner, 2026-12-10: «40: oui»). Every address
went through the pause list first. `db.108.jobs`, the API the page calls (`/client-api/get-job-search-web`), **is
not a route**: the pause list holds it for this card («API seule, pas l'onglet»), and the tab is the only reading.

0. **On by default.** The terms (`personal-use`, above) name no robot, so `checked_run.py tab 108-jobs --url
   https://108.jobs/job-search` answers 0 (it did on 2026-12-19 08:33:32 UTC).
1. Open `https://108.jobs/job-search` in the user's browser. **If the page shows a challenge — the «Vercel
   Security Checkpoint», a captcha, a wall — or lands as a `reload`, stop without clicking:**
   `checked_run.py browser 108-jobs --listed 0 --antibot`.
2. Bring the last `/job_detail/` card into view, about 2.5 s apart, **until the count stays the same three
   times** (six scrolls on 2026-12-19, 43 → 168). Read the count the page states, «ວຽກທີ່ເປີດຮັບສະໝັກທັງໝົດ: N».
3. Read each `a[href^="/job_detail/"]` once. **The ledger key is `108-jobs:<id>`**, the 24 hex digits ending the
   address. A card gives, in this order: employer, «N days ago» in Lao, title, province, and
   `DD/Mon/YYYY - DD/Mon/YYYY` — the posting date and the closing date. **A card whose closing date is past is not
   emitted**; one that closes today is open. A «recommended» block repeats some cards at the top: one row per id.
4. **Kept apart, never read as adverts:** the tenders, which sit in the same list under `/bidding/<id>` (8 on
   2026-12-19), and the posts taken from social networks (`/facebook-search`).
5. `checked_run.py browser 108-jobs --listed <distinct ids> --witness <the count stated> --title <first card's
   title> --url <its address> --text-chars <length of the first card's own text>`. **The card's text is the only
   body this route reads**: an advert page is never opened (below), so its length stands for the body.

**Never:** an advert page (`/job_detail/<id>` itself) — **it shows a view counter, «ຍອດເຂົ້າຊົມ: 70»**, on the
one opened on 2026-12-19 08:34:56 UTC to see what it holds, and every opening adds to it; it carried no text
beyond the card's fields. Nor sign-in, `/profile`, the employer side, or any `db.108.jobs` call by URL.

**The 6 not shown** (174 stated, 168 cards): not explained on 2026-12-19. On 2026-12-10 the two were equal
(165). The witness is passed to the contract as it stands; the gap is said in the report, never filled.

