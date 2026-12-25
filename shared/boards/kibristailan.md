# Board adapter — Kıbrısta İlan (`www.kibristailan.com`, Northern Cyprus): «KKTC'nin İş İlanları Sitesi», the jobs category of a classifieds site — **`kibristailan.py list --from`: the list pages the user's own browser saved, 16 rows a page; 262 listings stated on 2026-12-24, job seekers' posts among them and never emitted** (#723)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.kibristailan.com -->
<!-- script: kibristailan.py -->
<!-- countries: CYN -->
<!-- terms-read: no-clause · https://www.kibristailan.com/kullanim-kosullari-219464 · 2026-12-24 -->
<!-- content: measured · **the `/29220/is-ilanlari` page saved by the owner from their own browser after passing its check by hand, 2026-12-24 (59 170 B): `kibristailan.py list --from` read 14 job offers out of its 16 rows, the contract filled on 14/14; the other 2 rows were job seekers' own posts («İş arıyorum»), skipped; the page states 262 listings, seekers included; page 1 read, no walk yet — its pager links `/29220/is-ilanlari/2`** · 2026-12-24 -->
<!-- witness: the count above the list («kategorisinde 262 ilan bulundu»), against the rows read · 2026-12-24 -->
<!-- route: browser · 14 · 2026-12-24 -->

**What it is:** a Northern Cyprus classifieds site; category `29220` is its jobs section («İş İlanları»). Anyone may post there, so the jobs category mixes employers' offers with **job seekers' own posts** («İş arıyorum …», "I'm looking for work").

## The route

**Our client is served Cloudflare's challenge.**
- `/29220/is-ilanlari` answered 403 «Just a moment...» twice on 2026-09-18 (5 743 B, a moving fingerprint). A tab showed a challenge on 2026-12-10, and on 2026-12-24 the pilot's tab still showed «Vérification de sécurité en cours» after 20 s. It does not lift by itself (not Q75), and **nothing was clicked**.
- **The rules were never read as rules.** `_robots.allowed` said open, `certain: False`. A missed reading is an absence of rules (#283).
- **The user's own browser shows a check the user passes by hand** (Q40). The owner did so on 2026-12-24 and saved the page. The adapter never clicks, and asks nothing of the check.

**What the adapter does:**
- **`kibristailan.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.kibristailan.com/29220/is-ilanlari`, and pass its check by hand.
  2. Save the page as «Web page, HTML only».
  3. Run **`kibristailan.py list --from <file> […]`**.
- **For more,** the page's own pager links `/29220/is-ilanlari/N`, a path with no query; the run names the next one. Each page opened is saved and given to `--from`.
- **Never used:** the sign-in, the sign-up, the «İlan Ver» (post an ad) form, and the sort and view links.

## The page and the record

- **The rows** are `tr.satir_link` with `data-href`. The title link is `https://www.kibristailan.com/<slug>-<id>`, with non-ASCII slugs percent-encoded, as served.
  - `data-href` and the title link must end in the same id, or the row does not count (exit 6).
- **The record:**
  - id, address, title;
  - «Fiyat» as `pay`. «Görüşülür» (negotiable) sets `pay_negotiable`; «0» and an empty cell are no pay;
  - `posted_on`, from «23 Aralık 2026» (Turkish month names);
  - `city` and `district`, from the place cell («Girne» / «Çatalköy»).
- **Job seekers' posts are never emitted.** A row whose title begins «İş arıyorum» (any case) is a person describing themselves, not an offer. It is counted and named as skipped («2 job seeker post(s) skipped»).
  - The page's stated count (262) includes such posts, so offers read are always fewer than it.
- **Never emitted:** the thumbnails (their alt text repeats the title).

## Terms of use

**«Site Kullanım Koşulları»** (`https://www.kibristailan.com/kullanim-kosullari-219464`, 19 rules). The pilot read them in full, in a tab, on 2026-12-24 about 13:2xZ, after the owner had passed the check. They mostly bind people who post ads.

- **No clause names robots, automated access, scraping or AI** (`no-clause`).
- **§ 19:** the user «… her türlü resimleri, metin içeriklerini, … veritabanları, katalogları ve listeleri kopyalamayacağı, çoğaltmayacağı, dağıtmayacağı, işlemeyeceği … rekabete girmeyeceğini». That is, they will not copy, reproduce, distribute or process the site's images, texts, databases, catalogues or lists, nor compete with it.
- **Members:** the terms refer to an «Üyelik Sözleşmesi» (membership agreement) that binds members. We do not sign up.

**The reading** (the pilot, 2026-12-24): one job seeker reads the public jobs category in their own browser, keeping title, place, date and pay for themselves. Nothing is republished, redistributed or offered in competition, and each application goes to the source. **On by default.** If Kıbrısta İlan objects in writing, the board goes off.

## Tests

`tests/fixtures/kibristailan-list.html` is **cut** from the owner's page (md5 `7d38ae26…`): the count panel, the table's 14 job-offer rows, and the pager.

It is **scrubbed**:
- **the 2 «İş arıyorum» rows were dropped entirely**, since they describe people;
- every `<img>` was removed;
- no header, sign-in link, form, script or footer is in it.

The owner was not signed in (the page showed «Giriş yap», sign in). `test_the_fixture_carries_nothing_personal` holds this. The seeker filter is exercised on a real offer row whose title the test rewrites, never on a seeker's post.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-09-18 (two reads of `/29220/is-ilanlari`, both 403). **No rate was recorded:** the rules were never read as rules, so no `Crawl-delay` is known, and the adapter sends no request.

**Ticket:** #723 (adapter).

**Never:** an account, a sign-in, posting an ad, a seeker's post, the thumbnails.
