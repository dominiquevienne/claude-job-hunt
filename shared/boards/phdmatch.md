# Board adapter — PhD match (`www.phdmatch.org.tw`, Taiwan): a state-backed board for doctorate holders and private-school teachers — **1 885 posts stated, 10 a page, each opened for its closing day, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.phdmatch.org.tw -->
<!-- script: phdmatch.py -->
<!-- countries: TW -->
<!-- terms-read: none-found · https://www.phdmatch.org.tw/ · 2026-12-10 -->
<!-- content: measured · **`phdmatch.py list --pages 3`, exit 0: 3 of 190 pages read, 30 posts, 30 emitted, each with a closing day** · 2026-12-10 -->
<!-- witness: the home page stated 1 885 posts in the morning; the list states 190 pages of 10, which agrees · 2026-12-10 -->

**What it is:** A matching platform for doctorate holders and private-school teachers.

**The terms:** only a privacy page is linked; no terms were found (2026-12-10).

```
phdmatch.py list [--pages N] [--max-age DAYS]
```

- **`/JobList?page=2` answers the first page again.** The next pages come from the POST the page itself sends to
  `/JobList/GetJobs`: a page number, no token. The run sends the same, every 3 seconds, and stops if the answer holds no post.
- **3 pages by default, 20 at most in one run**; the run line says how many pages were not read.
- **The posting day can be in the future**: 2 of the 30 read. `posted` is then null and `posted_as_written` keeps it.
- Each post names a contact and often a telephone: never emitted.
- Its rules file does not read as one: the guard answers «no rules», not certain.
- The site also lists people looking for work: **never read.**

**Ticket:** #2292.

**Never:** an account, a CV or a job-seeker section, a contact.
