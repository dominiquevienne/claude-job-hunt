# Board adapter — TopCV (`www.topcv.vn`, Vietnam, TopCV JSC): a national job board — **`topcv.py list --from`: the list pages the user's own browser saved, 50 jobs a page; 802 stated on 2026-12-24** (#2746)

<!-- verified: 2026-12-24 -->

<!-- hosts: www.topcv.vn -->
<!-- script: topcv.py -->
<!-- countries: VN -->
<!-- terms-read: no-clause · https://www.topcv.vn/terms-of-service · 2026-12-24 -->
<!-- content: measured · **the `/viec-lam-tot-nhat` page saved by the owner from their own browser after passing its check by hand, 2026-12-24 (1 625 366 B): `topcv.py list --from` read 50 of its 50 cards, 50 distinct, the contract filled on 50/50 (salary bounds on 31, 19 «Thoả thuận»); the page states 802; page 1 read, no walk yet — its pager links `?page=2`** · 2026-12-24 -->
<!-- witness: the count above the list («Tìm thấy 802 việc làm»), against the cards read · 2026-12-24 -->
<!-- route: browser · 50 · 2026-12-24 -->

**What it is:** a national job board, with a CV builder, run by TopCV JSC. Its list mixes employers' own adverts with branded pages (`/brand/<brand>/tuyen-dung/…`).

## The route

**Our client is served Cloudflare's challenge.**
- On 2026-12-09, `robots.txt` answered (200, 337 B): `*` refused only CV paths (`/xem-cv/`, `/viet-cv/`, `/cv-ung-vien/`, `/private/`, `/p/`…) and declared a sitemap. The sitemap itself was a 403 block page.
- On 2026-12-24, **`/robots.txt` gave 403** (5 566 B, «Just a moment...», 12:43:12Z), and so did `/terms-of-service` (5 596 B, 12:43:20Z). A missed reading is an absence of rules, `certain: False` (#283). Not retried.
- **The user's own browser shows a check the user passes by hand** (Q40). The owner did so on 2026-12-24 and saved the page. The adapter never clicks, and asks nothing of the check.

**What the adapter does:**
- **`topcv.py list`** sends nothing. It says NOT READ and names the BROWSER ROUTE (exit 9).
- **The procedure:**
  1. Open `https://www.topcv.vn/viec-lam-tot-nhat`, and pass its check by hand.
  2. Save the page as «Web page, HTML only».
  3. Run **`topcv.py list --from <file> […] [--read-at YYYY-MM-DDTHH:MMZ]`**.
- **For more,** the page's own pager links `?page=N`; the run names the next one. Each page opened is saved and given to `--from`.
- **The CV paths are never asked**, nor is any sign-in, apply or save control.

## The page and the record

- **The cards** are `div.job-item-default` with `data-job-id`. The title link takes one of two forms, `https://www.topcv.vn/viec-lam/<slug>/<id>.html` (40 of 50) or `https://www.topcv.vn/brand/<brand>/tuyen-dung/<slug>-j<id>.html` (10).
  - Each link carries a `?ta_source=…` tracker, which is **never kept**.
  - The address's id must equal `data-job-id`, or the card does not count (exit 6).
- **The record:**
  - id, address (without the tracker), title, employer;
  - the places («Hà Nội & Hải Phòng (mới)» → two);
  - the salary as printed, with its bounds: «15 - 25 triệu» → VND 15 000 000–25 000 000, «Từ …» a floor, «Tới …» a ceiling, «5,000 - 7,000 USD» in USD. «Thoả thuận» (negotiable) keeps the text and no bounds;
  - `closes_at`, from «Còn N ngày để ứng tuyển» (days left), counted from `--read-at`;
  - `updated_at`, from «Cập nhật N giây/phút/giờ/ngày trước», with its `updated_precision`.
- **Two labels share `class="address"`:** the places, and «Cập nhật…». They are told apart by their text, never by their order.
- **Never emitted:** logos, the tracker, the apply and save controls (both lead to a sign-in), and the relevance stars.

## Terms of use

**«Điều Khoản Dịch Vụ»** (`https://www.topcv.vn/terms-of-service`, linked by the list page), TopCV JSC. The pilot read all 12 sections in Vietnamese, in a tab, on 2026-12-24 about 13:0xZ. The owner reported no challenge that time.

- **No clause names robots, automated access, scraping, data mining or AI** (`no-clause`).
- **§ 6, intellectual property:** the user may not «sao chép, sửa đổi, điều chỉnh, chuẩn bị các sản phẩm phái sinh dựa trên, thực hiện, hiển thị, xuất bản, phân phối, truyền đi, phát, bán, cấp phép hoặc khai thác Nội dung TopCV» (copy, modify, make derivatives of, display, publish, distribute, transmit, sell, license or exploit TopCV Content). The logo, page headers and scripts are trademarks.
- **§ 3:** an account is needed «để sử dụng Dịch vụ» (to use the Service). That covers posting and applying; the public list is readable without one.
- **§ 11:** Vietnamese law, the Hanoi courts.

**The reading** (the pilot, 2026-12-24): one job seeker reads the public list in their own browser, keeping title, employer, place and date for themselves. Nothing is republished or redistributed, and each application goes to the source. **On by default.** If TopCV objects in writing, the board goes off.

## Tests

`tests/fixtures/topcv-list.html` is **cut** from the owner's page (md5 `7d27ab7a…`): the count heading, twelve cards chosen for their shapes (both address forms, every salary form, one and two places), and the pager.

It is **scrubbed**: every `<img>`, every query on an address (`?ta_source=…`), the apply button and save control, the relevance stars, the address tooltip's HTML and `data-u-sr-id`. No script, search form, account menu, auth object or tracking is in it. The owner was not signed in (`"isAuth":false`, not copied). `test_the_fixture_carries_nothing_personal` holds this.

**Read** by `bin/fetch-body.py` as Claude-User: on 2026-12-09 (the rules and the sitemap), and on 2026-12-24 (the rules and the terms, both 403; the last request at 12:43:20Z). **No rate was recorded:** on 2026-12-09 the rules declared no `Crawl-delay`, and the adapter sends no request.

**Ticket:** #2746 (adapter).

**Never:** an account, a sign-in, a CV or CV path (`/xem-cv/`, `/viet-cv/`, `/cv-ung-vien/`, `/p/`), the apply or save controls, the tracker.
