# Board adapter — Ergasiatora (`ergasiatora.gr`, Greece): shipped as `ergasiatora.py` — **vacancies written up as short articles, with their place and trade; no closing date, and no employer field**

<!-- verified: 2026-12-10 -->

<!-- hosts: ergasiatora.gr -->
<!-- script: ergasiatora.py -->
<!-- countries: GR -->
<!-- terms-read: none-found · https://ergasiatora.gr/ · 2026-12-10 -->
<!-- content: measured · **`ergasiatora.py list`, 2026-12-10 20:48:01–20:48:16Z, exit 0: 282 articles stated since 2026-11-10, 282 distinct read over 3 pages, 282 emitted, 0 unreadable** · 2026-12-10 -->
<!-- witness: the list's own total since the date asked, `X-WP-Total: 282`, equal to the distinct articles read · 2026-12-10 -->

**What it is:** a Greek jobs-news site whose writers turn vacancies into short articles. Its archive goes back to 2017.

**The rules:** `robots.txt` refuses `ClaudeBot` by name and leaves `*`, which applies to Claude-User, open. `/feed/` is
refused to everyone and is never asked for. The file also carries `Content-Signal: search=yes, ai-train=no,
use=reference`, read as `shared/robots-policy.md` says: a title and a link are a reference, and nothing is trained.

**The terms:** only a privacy policy is linked; no terms were found on 2026-12-10.

**The route:** the page `/aggelies-ergasias` declares its list in its own head (`rel="alternate"`, JSON). It is WordPress's
public one, with no key and no special header, asked for 100 articles at a time since a date. **The text and the writer's
name are not among the fields asked for**, so they are never sent to us.

**What the row does not know:**
- **The closing date:** no article gives one. `--days` (30, 60 at most) counts from the posting. Open the article first.
- **The employer:** the site has no such field. Its tags name a trade («ΕΣΤΙΑΣΗ & ΤΟΥΡΙΣΜΟΣ») and sometimes a firm («MIKEL
  COFFEE») in one list that does not say which is which, so `tags` is given as written.

**Never sum it with another board:** some articles write up vacancies published elsewhere.

**Counted apart:** recruitment news and public contests, by the words of the title or by a second category of the site.
None was met in the 282 articles of the measure.

**Filters:** `--place` and `--word`, in Greek, accents and final sigma ignored. They filter what is emitted, not what is read.

**Never emitted:** the text, the writer's name, a contact.
