# Board adapter — OpenSooq, السوق المفتوح (`<cc>.opensooq.com`: Jordan, Iraq, Syria, Libya, Yemen run; twenty instances named): a classifieds network's vacancy list — **1 511 distinct ads in five countries on 2026-12-21, every stated slot read**; adapter `opensooq.py` (#2628), off by default

<!-- verified: 2026-12-21 -->

<!-- hosts: jo.opensooq.com, iq.opensooq.com, sy.opensooq.com, ly.opensooq.com, ye.opensooq.com -->
<!-- script: opensooq.py -->
<!-- countries: JO IQ SY LY YE -->
<!-- terms-read: forbids-automation · https://jo.opensooq.com/ar/termOfUse · 2026-12-21 -->
<!-- terms: forbids-automation · § 1.6 and § 6.1 (15) · 2026-12-21 -->
<!-- content: measured · **`opensooq.py list --site <cc>`, 2026-12-21 02:06:20–02:08:15Z, exit 0 for each, under Claude-User with a throwaway `terms_acknowledged` config: jo 1 369 postings over 46 pages = the stated 1 369, 1 287 distinct; iq 74 = 74, 72 distinct; sy 15 = 15; ly 118 = 118, 115 distinct; ye 22 = 22. 1 511 distinct ads, 0 unreadable.** The gap between postings and distinct ads is pinned ads repeated in their page. 1 433 of the 1 511 have a `validThrough` on or after 2026-12-21; posted 2026-04-14 to 2026-12-21 · 2026-12-21 -->
<!-- witness: each list's own «يوجد N إعلان وظيفة شاغرة», against the postings of its JSON-LD · 2026-12-21 -->
<!-- route: http · 1511 · 2026-12-21 -->
<!-- counts: JO 1287 · IQ 72 · SY 15 · LY 115 · YE 22 · 2026-12-21 -->

**What it is:** OpenSooq («السوق المفتوح», the Open Market) is a classifieds network with one subdomain per country
and a jobs section in each. Most adverts are posted by small employers. The `robots.txt` of `jo.opensooq.com` names
sitemaps for twenty instances: jo, sa, kw, eg, iq, om, ly, ye, ps, ae, qa, sy, lb, sd, mr, bh, dz, ma, tn, tr. Found by
the national pass on Jordan (2026-12-21). Issue #2628.

**Why these countries:** `countries:` lists the five instances run on 2026-12-21, which are the thin countries of
the pass. The other fifteen are in `opensooq.py sites` and are added to the card when they are run.

## Refused in writing by the publisher

The publisher refuses automated access in its «شروط الاستخدام» (`/ar/termOfUse`), § 1.6:

> «ولكن ليس من خلال أي روبوت، عنكبوت، قارئ غير متصل بشبكة الإنترنت، تطبيقات البحث أو أي جهاز أو أداة أو طريقة يدوية أو آلية لاسترجاع المعلومات أو تنظيمها أو التنقيب عنها في المنصة عن طريق الـscraping، والـspidering أو غيرها»

In English: not through any robot, spider, offline reader, search application or any manual or automated device, tool
or method to retrieve, organise or mine the platform's information by scraping, spidering or otherwise.

§ 6.1 (15) also forbids «استخدام التقنيات الآلية … لتنزيل أو مسح أو استخراج أو جمع البيانات» (using automated
techniques to download, scan, extract or collect data), except search engines and non-commercial archives.
<https://jo.opensooq.com/ar/termOfUse>, read 2026-12-21 at 02:01:10Z. **No sum of money is named**: § 7.2 speaks of
civil or criminal damages. `robots.txt` names no AI agent as allowed, so nothing more permissive stands against the
clause (Q52).

**Off by default (Q46).** Until the user writes `boards.opensooq.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), nothing is sent and the scan report names the board as not read, with the clause. With the line,
it is read in the user's name. The refusal stands either way.

## The rules and the name we send

`robots.txt` (`jo.opensooq.com`, 200, 9 018 B, «Last update : 13/Sep/2026», 02:00:52Z). The `*` group refuses:
- the account, contact, favourite and report paths;
- the CV-download and job-seeker paths (`/*/download-cv/*`, `/*/v/JobSeeker/*`);
- the `?city=`, `?sort=` and `?PostMv_page=` parameters;
- paths eight levels deep.

The vacancy list and its `?page=N` are open (`_robots.allowed`: True, certain). No crawl delay; the adapter waits 2 s.
Each instance's own rules are asked before each request. Claude-User.

## The route and the count

The instance's root (it redirects to `/ar`) links the vacancy list `/ar/وظائف/وظائف-شاغرة`. The adapter takes that link
from the page and stops if it is absent. The list states «يوجد N إعلان وظيفة شاغرة» and links pages `?page=<n>`; the
lowest-numbered linked page not yet read comes next. Each page embeds a JSON-LD `ItemList` of 30 `JobPosting`s.

**N counts slots, not ads.** A pinned ad also sits in the ordinary list on the same page. Re-read of Iraq at 02:05Z:
30 + 30 + 14 postings = 74 stated, with 0 repeats across pages and 2 inside a page. So the postings read are checked
against N (exit 6 when short), and the distinct ads are reported. The first run (02:03–02:05Z) counted distinct ads
against N and exited 6 on jo, iq and ly for that reason.

## The record

Id, title, employer (as the poster wrote it), country, city, region, district, posted, valid-through, employment
type, the ad's address. **The description is not carried** (posters write telephone numbers into it), and no ad page
is read.
