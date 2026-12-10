# Board adapter — Supreme Court of Judicature (`supremecourt.gy`, Guyana): one employer's vacancies, shipped as `supremecourt_gy.py` — **9 vacancies all marked «Open», 0 emitted: their advertisements date from April and May 2026**

<!-- verified: 2026-12-10 -->

<!-- hosts: supremecourt.gy -->
<!-- script: supremecourt_gy.py -->
<!-- countries: GY -->
<!-- terms-read: none-found · https://supremecourt.gy/ · 2026-12-10 -->
<!-- content: measured · **`supremecourt_gy.py list`, 2026-12-10 20:07:08–20:07:30Z, exit 0: 9 vacancies in the table, all «Open», all set aside for their age, the newest file of 2026-05-20** · 2026-12-10 -->
<!-- witness: none written by the site; the table has no pager and shows 9 · 2026-12-10 -->

**What it is:** the vacancies of Guyana's courts, from janitor to registrar.

**No terms of use found**, 2026-12-10, and no `robots.txt` (404). 2 s between requests is ours.

**The route:** `/vacancies`, one table: the post, its PDF files and a status. Then one HEAD request for
each file named «Advertisement», which downloads nothing and gives the day it was put on the server.

**Traps:**

- **«Open» proves nothing**: the nine rows say it, and their advertisements were put there between
  16 April and 20 May 2026. The closing date is inside the PDF, which is not opened.
- **So the age of the file decides**: 60 days, `--max-age` to change it. A run that emits nothing says
  «0 open today among the 9 read»: the board was read, it has nothing recent.
- A file put back on the server without a change would look new. A vacancy whose files give no date is
  emitted and counted.
- The application and referee forms ask for a person's details: never opened.

**Never:** an account, a CV or a job-seeker section, a contact.
