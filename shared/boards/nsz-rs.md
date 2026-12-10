# Board adapter — NSZ, Nacionalna služba za zapošljavanje (`nsz.gov.rs`, Serbia): the public employment service, shipped as `nsz_rs.py` — **397 adverts stated, 397 read over 20 pages, 396 emitted, each with its closing date**

<!-- verified: 2026-12-10 -->

<!-- hosts: nsz.gov.rs -->
<!-- script: nsz_rs.py -->
<!-- countries: RS -->
<!-- terms-read: no-clause · https://nsz.gov.rs/nsz/uslovi-i-prava-koriscenja/4098 · 2026-12-10 -->
<!-- content: measured · **`nsz_rs.py list`, 2026-12-10 13:20:20–13:21:04Z, exit 0: 397 distinct adverts read over 20 pages against «Послови ( 397 )», 396 emitted, 1 volunteering set apart, 0 closed, 0 page unread.** Earlier measurement (ab, 08:17:40Z): 386 stated, 19 × 20 + 6 · 2026-12-10 -->
<!-- witness: the list's own «Послови ( N )», reached exactly · 2026-12-10 -->

**The terms**, read on 2026-12-10 at 18:09Z: The service keeps its copyright, and «Прeузимањe садржаjа вeсти, наjава, саoпштeња и других инфoрмациjа … je дoзвoљeнo уз навoђeњe извoра»: taking the information is allowed when the source is named. Quoted in the page’s own mixed letters.

**What it is:** Serbia's public employment service. Europass links it.

**The rules:** `robots.txt` is `User-agent: *` with an empty `Disallow:` (24 bytes, read whole). The
terms of use (`/nsz/uslovi-i-prava-koriscenja/4098`, read 2026-12-10 13:14:26Z) do not mention
automated access, and allow the information meant for job seekers to be taken with the source named.
2 s between requests is ours.

**The route:** `/employee/jobs/search`, 20 rows a page, then `?page=N` to the highest page its pager
names. Each page must name itself as the current one. One more request asks the form's own filter for
volunteering (`?labor_type_id[]=6`). The form's hidden token is not sent and is not needed.

**The record** comes from the row: id, title, employer, place, closing date. The text is as served,
Cyrillic or Latin, never transliterated. On 2026-12-10 no field was empty on any of the 396 records.
Seven adverts were set against their own pages (105256, 105255, 105252, 105238, 105012, 104685 and
104869): title, employer, place and closing date agree.

**Traps:**

- **The employer's line ends with a town** that is not part of its name and is not always the place of
  work («SET UP SYSTEMS DOO KRAGUJEVAC  Ужице»). It is cut off at the last double space.
- **The place of work is in the row inside an HTML comment.** It is the same text as the advert's
  «Место рада». 6 adverts name two or three places.
- **The row does not say that an advert is volunteering.** Only the filter or the advert's «Врста рада»
  does. The one set apart on 2026-12-10 (104869) reads «Волонтирање» on its page.
- **No posting day in the list.** The advert's page has it («Временско трајање огласа за посао»), and no
  advert page is opened. Every row had a closing date, so `--max-age` set nothing aside.
- **`country` is `RS` for the Serbian municipalities of the form's own list.** It is left empty for
  «Иностранство» (abroad) and for the Kosovo municipalities the list also holds: 2 adverts
  (Вучитрн, Глоговац). The place is emitted.
- The menu also links adverts «са портала Инфостуд» and «Лако до посла». They are other pages, not
  part of this list and not read.

**Not carried:** the advert's text, the posting day, the type of work, and the telephone and e-mail the
text often gives. Applying needs an account on the site. A telephone or an e-mail in a title is struck
out and declared (1 title on 2026-12-10). A sole trader's registered name is a person's name, and it
stays in `employer`; a street address written in a title or an employer's line stays too.

**Ticket:** #2187 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
