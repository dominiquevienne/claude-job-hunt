# Board adapter — Career Point Kenya (`www.careerpointkenya.co.ke`, Kenya): an editorial jobs site — **the sitemap walk: 13 recent adverts, 7 open, against «29,087 results»**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.careerpointkenya.co.ke -->
<!-- script: careerpointkenya.py -->
<!-- countries: KE RW TZ -->
<!-- terms-read: none-found · https://www.careerpointkenya.co.ke/jobs/ · 2026-12-10 -->
<!-- content: measured · **`careerpointkenya.py list`, exit 0: 1 of 29 post sitemaps read, 230 posts in it, 13 of the last 60 days opened, 7 emitted, 6 closed by their own text. `/jobs/` states 29,087 results: an archive since 2011** · 2026-12-10 -->
<!-- witness: none usable: the 29 087 is the archive; the newest sitemap dates every post in its address · 2026-12-10 -->

**What it is:** a Kenyan site of adverts written up by its editors.

**The terms:** none found. The list page links only a privacy policy, which says nothing of automated access or copying.

```
careerpointkenya.py list [--max-age DAYS]
```

- **The pager of `/jobs/` serves page 1 again** over plain HTTP, so the walk is the newest post sitemap. The run reads the one before
  only while the newest holds nothing but recent posts.
- **The closing date is in the text** («to [address] by 23rd November 2026»). A date that belongs to the work is not one: an advert
  asks for a proposal «by 15th Dec 2026» and for applications by 9 December.
- **No employer field**: the name ends the title and is emitted as `employer_in_title`.
- **Not only Kenya**: adverts for Rwanda and Tanzania sit under «Jobs In Kenya». `country` says so.

**Ticket:** #2211.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
