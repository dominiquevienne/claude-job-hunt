# Board adapter — Edupstairs, teaching posts (`www.edupstairs.org`, South Africa): school posts copied from the provincial notices — **96 adverts, equal to the total stated, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.edupstairs.org -->
<!-- script: edupstairs.py -->
<!-- countries: ZA -->
<!-- terms-read: none-found · https://www.edupstairs.org/teaching-posts/ · 2026-12-10 -->
<!-- content: measured · **`edupstairs.py list`, exit 0: 96 adverts read on 6 pages, the site states 96, 93 emitted, 3 with no closing date and older than 60 days** · 2026-12-10 -->
<!-- witness: the site states «96 teaching posts found», equal to the cards read · 2026-12-10 -->

**What it is:** A South African education site that publishes teaching vacancies.

**The terms:** no page of terms was found in the pages read (2026-12-10).

```
edupstairs.py list [--max-age DAYS]
```

- **It relays notices published elsewhere**: `provenance` says so. Never add its number to an official source's.
- `title` is the subjects of the post, `employer` the school. One advert can hold several posts: `posts` is a field.
- The card can print the school's street: the province is emitted, the street is not, and the record says so.
- The sitemap is an archive and is not read. Nor is the site's section of public-service posts (DPSA).

**Ticket:** #2282.

**Never:** an account, a CV or a job-seeker section, a contact.
