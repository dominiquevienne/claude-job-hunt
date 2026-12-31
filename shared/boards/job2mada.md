# Board — Job2Mada (`www.job2mada.com`, Madagascar): a Malagasy job board, a React application — **browser route, off by default: the publisher forbids «Scraping automatisé» in writing; a tab on `/jobs`, «📋 100 offres affichées» and three «Offres à la Une» on 2026-12-31, no pager** (#2927)

<!-- verified: 2026-12-31 -->

<!-- hosts: www.job2mada.com, job2mada.com -->
<!-- script: none -->
<!-- countries: MG -->
<!-- terms-read: forbids-automation · https://www.job2mada.com/terms · 2026-12-31 -->
<!-- content: measured · **one tab (the pilot's), 2026-12-31 within 12:16–12:33Z, text rendered by the browser, no challenge: «Offres d'emploi» / «Voir toutes les offres d'emploi» → `/jobs`; a location filter (24 towns), three «Offres à la Une» cards, then «📋 100 offres affichées»; no pager or «load more» found; a card gives title, employer, town (or «Dans tout Madagascar»), an age («Il y a 4 semaines»), a view count, a snippet, category, contract (CDI/CDD/Freelance), level (Intermédiaire/Senior), «🏠 Remote» when it applies, and the closing date («07/01/2027»); an ad is `/jobs/<20-hex id>` (`/jobs/6b1804450003f28d96e7`).** No ad page opened · 2026-12-31 -->
<!-- witness: the list's own «📋 N offres affichées» (100 on 2026-12-31) — what the page DISPLAYS, not a stated total; report «n read of N displayed», never «all» · 2026-12-31 -->
<!-- route: browser · 100 · 2026-12-31 -->
<!-- terms: forbids-automation · § 6 «Comportements strictement interdits» · 2026-12-31 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 6 «Comportements strictement interdits», under «Activités techniques»:

> «Scraping automatisé»

<https://www.job2mada.com/terms>, read in the pilot's tab on 2026-12-31 (rendered client-side; on 2026-12-25 our client got only the application shell, 200, 12 012 B).

Scope: the same list forbids «Injection de code malveillant», «Surcharge des serveurs» and «Contournement des mesures de sécurité». The consequence stated is «la suspension immédiate du compte, la suppression du contenu, et dans les cas graves, des poursuites judiciaires»; no sum of money is named. § 9 grants a «Licence d'utilisation personnelle», «Pas de reproduction commerciale». The page says «Dernière mise à jour : 31/12/2026» and «Version : 1.0», a date equal to the day of reading, so it is probably generated; that does not change the clause.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.job2mada.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab job2mada`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
in the user's name. The refusal stands either way.

## Rules

`robots.txt` (`bin/fetch-body.py` as Claude-User, 2026-12-25 17:12:09Z: 200, 306 B, md5 7dea48f092d9; re-read in the pilot's tab, 2026-12-31): `User-agent: *`, `Allow: /`, `Disallow` on `/dashboard/`, `/profile/`, `/my-*`, `/auth/`, `/messages/`, and four sitemaps, `https://job2mada.com/sitemap-jobs.xml` among them. **`/jobs` and `/jobs/<id>` are not refused.**

## The tab (2026-12-31)

**The recipe.**
1. `python3 "$S/checked_run.py" tab job2mada --url https://www.job2mada.com/jobs` first (SKILL.md); exit 9 without the user's line → open no tab.
2. Open `https://www.job2mada.com/jobs` (the home page's «Offres d'emploi»). **A check that lifts by itself is waited out and read after (Q75); one that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so.**
3. Wait for the list to render (the server body is a shell). Read «📋 N offres affichées» (the witness), then the three «Offres à la Une» and the cards in rendered order.
4. **No pager was found on 2026-12-31**: the page shows 100. If more are wanted, the location filter is the site's own control; no address is composed.
5. Each card's own link is the record's address, **as the page gives it**: `/jobs/<id>`, a 20-character hex id.

**A card:** title, employer, town or «Dans tout Madagascar», the age («Il y a 4 semaines»), a view count, a snippet, category, contract, level, «🏠 Remote» when it applies, and «07/01/2027», the closing date.

**The record:**
- `id` and `ledger_id` `job2mada:<id>`, the hex id of the card's own link;
- `title`, `employer`, `place` (the town; «Dans tout Madagascar» → nationwide), `category`, `contract`, `level`, `remote` when shown, `url`;
- `closes` from the DD/MM/YYYY date; `posted_ago` as printed, a day not claimed beyond what the phrase gives;
- the snippet's length only; the view count is never kept.

**Traps:**
- **«Offres à la Une» repeat** in the list below them: dedupe by id.
- **«100 offres affichées» is what the page displays,** possibly a cap: never reported as the board's total.
- The rendered terms carry the day's date: compare the clause, not the date, when re-reading.

**Not measured on 2026-12-31:** an ad page (its fields), whether more than 100 exist, and `sitemap-jobs.xml` (which may list the ads; not read).

**Never:** an account, `/dashboard/`, `/profile/`, `/my-*`, `/auth/`, `/messages/`, a phone number or an e-mail address from an ad.
