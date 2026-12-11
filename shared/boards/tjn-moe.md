# Board adapter — Teaching posts in higher education (`tjn.moe.edu.tw`, Taiwan): the Ministry of Education's university posts — **449 notices read of 453 stated, each with its closing day, plain HTTP, a slow host**

<!-- verified: 2026-12-11 -->

<!-- hosts: tjn.moe.edu.tw -->
<!-- script: tjnmoe.py -->
<!-- countries: TW -->
<!-- terms-read: no-clause · https://tjn.moe.edu.tw/EduJin/Front/Declare?uid=2 · 2026-12-10 -->
<!-- content: measured · **one read of the whole list, 15:09 to 15:28 UTC: 23 pages, all HTTP 200, 449 notices, all different and all emitted** · 2026-12-11 -->
<!-- witness: the ministry states 453 on the first page, 4 more than the notices read; not explained · 2026-12-11 -->

**What it is:** The national list of teaching posts in Taiwanese universities. It publishes no `robots.txt` (404).

**The terms:** the site's page on security and privacy, <https://tjn.moe.edu.tw/EduJin/Front/Declare?uid=2>, read on 2026-12-10, has no clause on
automated reading. No other terms were found.

```
tjnmoe.py list [--pages N] [--max-age DAYS]
```

- **The whole list takes about 20 minutes** at the speed of 2026-12-11: run it in the background, or read the newest with `--pages 3` (20 a page).
- **Four notices were missing from that read: 449 read, 453 stated. The gap is not explained.** The pages were not kept, nor the total stated on the
  last one. Notices withdrawn during the read would explain it, and so would a total that counts notices the list does not show.
- **The host slowed down during that read.** Pages 2 to 9 came in about 2 seconds each, pages 10 to 23 in 76 to 78 seconds each. The cause is not
  established, and it is not shown to be a limit on the number of requests. A hypothesis only, not tested: macOS gives up a connection without an
  answer after about 75 seconds, so a first address of the host (IPv6?) may have gone silent before a second one answered.
- **The run rests 10 seconds after each answer.** It stops at the first page that fails, and asks nothing more after a page that took more than 90
  seconds. Each page is emitted as soon as it is read.
- **A list that is not whole is said to be a part** (exit 6), with the number read and the number stated on the last page read. It says the same when
  every page came and the count is short. `--pages` is a choice, not a failure: exit 0, and the run says the list is not whole.
- The read of 2026-12-11 was made with a draft that counted its 10 seconds from one request to the next. The rest after the answer, the stop at 90
  seconds and `--pages` are tested without the network; no run was made with them.
- Two notices gave their day as year 0115, the year of the Republic: it is read as 2026.
- The page writes each notice twice, for a wide screen and for a telephone: only the first copy is read.
- Part-time and project posts are mixed with permanent ones: the title says which.
- **A contact stands on the notice, which is never opened.** An e-mail or a telephone written in a title is taken out.

**Ticket:** #2291.

**Never:** an account, a CV or a job-seeker section, a contact.
