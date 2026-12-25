# Board adapter — JobLab.kg (`joblab.kg`, Kyrgyzstan): the same platform as JobLab.by — **`joblab.py --host kg`, the one list page its rules leave open** (30 rows against the 283 it states), a declared sample bounded by the rules; no advert page, no description

<!-- verified: 2026-12-24 -->

<!-- hosts: joblab.kg -->
<!-- script: joblab.py -->
<!-- countries: KG -->
<!-- terms-read: no-clause · https://joblab.kg/about.php · 2026-12-24 -->
<!-- content: measured · **`joblab.py list --host kg` read `/vacancy.php` once on 2026-12-24 at 10:54:56Z: 30 rows**, with title, pay, city, employer and terms on all 30 (Бишкек 23, Ош 3). The date was read on 7 of them, and on all 30 of the page saved at 10:56:00Z once the older-row markup was read · 2026-12-24 -->
<!-- witness: the page states «283 вакансий», printed beside the 30 read. The rules refuse the pager, so the 30 are a sample, never a ratio of coverage · 2026-12-24 -->

**Found by the KG coverage pass of 2026-12-23** (#2826). `joblab.kg` is linked from Kaktus.media's guide «Как найти работу в Кыргызстане. Список онлайн-сервисов». It is **the same platform as JobLab.by** (`joblab-by.md`): the same `robots.txt` layout, the same `/vacancy.php`, the same row markup. It is not the HeadHunter network.

**`joblab.py list --host kg [--limit N]`** reads `/vacancy.php`: 30 rows, newest first.
- **The record:** id, address, title, pay as printed (in сом), the city, the employer, the terms and the date posted.
- **`ledger_id` is `joblab-kg:<id>`**, so the Belarusian keys `joblab:<id>` are unchanged.
- The description (`p.descr2`) is never emitted, and no advert page is opened.

**The rules** (`robots.txt`, read 2026-12-23 at 16:09:33Z, 520 B): `*` refuses `/*?*`, `/*page`, `/about.php`, `/privacy.php`, `/contact.php`, `/jobseekers/`, `/employers/` and `/resume/`. `/vacancy.php` is open, but its pager is a query and is refused in writing. **One page is read, and the walk never goes further.**

**A trap, found on this instance:** a row posted today wraps its date in `<font color="#009900">`, but an older row prints it bare in its `div.small`. The first pattern read only the first form, 7 dates out of 30. Both forms are read now, and a test pins them with the two markups verbatim.

## What the terms of use say

<https://joblab.kg/about.php>, read 2026-12-24 (PDF printed by the owner from this address on 2026-12-24 and read locally (Q93, Q68); no request was sent). The rules refuse that path to us.

«Пользовательское соглашение и политика конфиденциальности», about «сайта JobLab.kg». It is **word for word the JobLab.by agreement** read on 2026-12-18, except for two places: «в Кыргызстане» for «в Беларуси» (§ 1.1), and «направленности Сайта – Кыргызстан». **No clause names robots, scraping, automated access or AI.** So `no-clause`, **on by default**.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-23 (rules, root) and 2026-12-24 (`/vacancy.php`, 10:56:00Z, 57 790 B, saved as the date fixture). The script ran once against the site, on 2026-12-24 at 10:54:56Z.

**Ticket:** #2826.

**Never:** a pager page or any query, an advert page, the description, a CV (`/resume/`), the job-seeker or employer sections, a contact.
