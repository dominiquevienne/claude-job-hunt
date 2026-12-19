# Board adapter — State civil-service agency (`mkk.gov.kg`, Kyrgyzstan): **103 competition notices posted in the 60-day window, read on 2026-12-19 from the site's WordPress API; 32 news posts set aside** — a notice announces one body's competition, often for several posts

<!-- verified: 2026-12-19 -->

<!-- hosts: mkk.gov.kg -->
<!-- script: mkk_gov_kg.py -->
<!-- countries: KG -->
<!-- terms-read: none-found · https://mkk.gov.kg/ · 2026-12-19 -->
<!-- content: measured · **`mkk_gov_kg.py list`, 2026-12-19 15:46:43Z, exit 0: 144 categories named; 2 pages of posts since 2026-10-20, 136 posts; 32 set aside as the agency's news or courses, 1 with an empty title; 103 notices emitted, the newest 2026-12-18** · 2026-12-19 -->
<!-- witness: none — the API's own total (`X-WP-Total`) travels in a header our reader does not return; the run counts what it read · 2026-12-19 -->

**Terms:** none found. The root (2026-12-19 15:44:42Z) links no legal text, only news, competitions by region, the cadre reserves and a site map. Class: `none-found`.

**Rules** (`/robots.txt`, 15:44:35Z): `*` is refused only `/wp-admin/`. `allowed()` gives `/wp-json/wp/v2/posts` as open, certain.

## The adapter

Added by issue #2521.

- **Categories first.** `/wp-json/wp/v2/categories?per_page=100`, read to a short page. On 2026-12-19 there were 144, in Russian and Kyrgyz, one per body or region: «Ош областы боюнча сынактар», «Вакансии по Чуйской области», «Борбордук мамлекеттик органдарга сынактар (Бишкек шаары боюнча)»… Zero-width spaces in their names are removed.
- **Then the posts of the window.** `/wp-json/wp/v2/posts?after=<today − max-age>&per_page=100`, newest first, read to a short page. The server applies the window.
- **What is not a competition.** A post whose every category is the agency's news («Күн тартибинде», «Жаңылыктар», «Новости»), training abroad («курсы в Японии»), the legal base or «Uncategorized» is set aside and counted. A competition also filed under news is kept. A post with a category the list does not name is kept and counted.
- **A notice is not a job.** The title is usually the announcing body («Өзгөн шаардык мэриясы», «Жалпак-Таш айыл өкмөтү»). The region is the category's name. The posts themselves are in the notice, which is not opened.
- **An empty title** (`/58663-2/02/`, posted 2026-11-02, the one case in 136) is counted apart, not as a misreading.

**Regions on 2026-12-19:** central bodies in Bishkek 25, Osh 14, Batken 14, Chüy 10, Jalal-Abad 10, Issyk-Kul 9, Naryn 8, Talas 7, and the rest.

**Tests**: `tests/test_mkk_gov_kg.py`, offline.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12). A search named it as the civil service's portal (the National Investment Agency's vacancies page sends readers there). Other Kyrgyz boards: `employment-kg.md`, `jumush-kg.md`.
