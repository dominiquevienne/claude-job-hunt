# Board adapter — MindKey Recruiting (a Danish ATS, one instance per employer): **`mindkey.py` reads an instance's server-rendered vacancy table** — first instance Avannaata Kommunia (Greenland)

<!-- verified: 2026-12-23 -->

<!-- hosts: mkjobavannaata.azurewebsites.net -->
<!-- script: mindkey.py -->
<!-- countries: GL -->
<!-- terms-read: none-found · https://avannaata.gl/ · 2026-12-23 -->
<!-- content: measured · **`mindkey.py list --url https://mkjobavannaata.azurewebsites.net/da-dk/default.aspx?VLOCATIONID= --employer 'Avannaata Kommunia' --country-code GL`, 2026-12-23 15:38:36 UTC, exit 0: 9 vacancies read**, posted from 2026-12-02 to 2026-12-18; the page is the whole list and states no count · 2026-12-23 -->
<!-- witness: none — the table states no count; its rows are the whole answer · 2026-12-23 -->

**Found by the GL coverage pass of 23.12** (issue #2815). Avannaata Kommunia's own ads name `avannaata.gl` as where to apply (web search, 2026-12-23). Its page `avannaata.gl/ledige-stillinger` (15:32:39Z) embeds the list in an iframe from the MindKey instance `mkjobavannaata.azurewebsites.net`. Other employers that recruit with MindKey have their own instance, which the user finds the same way, from the iframe of the employer's own vacancy page. It is never composed.

## Rules and terms (2026-12-23)

- **Rules:**
  - `mkjobavannaata.azurewebsites.net/robots.txt`: **404** (15:37:36Z), so there are no rules.
  - `avannaata.gl/robots.txt`: Cloudflare's managed set. ClaudeBot is refused and Claude-User is not named, so the path is open to us (07.09); `Content-Signal: search=yes,ai-train=no,use=reference`.
  - No `Crawl-delay`; one request per run.
- **Terms:** `avannaata.gl`'s root (15:32:20Z) and the MindKey page link none: `none-found`.

## The route

`/<lang>/default.aspx?VLOCATIONID=` is an ASP.NET WebForms page with one table. Each row (`tr.even`/`tr.odd`) has:
- the posting date (`div.startDate`, `18-12-2026`);
- the title, linking to the vacancy **on the employer's own site** (`avannaata.gl/ledige-stillinger/stillingsopslag/?sc_lang=dk&VID=181226-2`);
- a summary;
- the deadline (`div.endDate`).

There is no pager and no stated count. The page's form posts back to itself (`__VIEWSTATE`); the script never posts.

## The adapter

```
python3 skills/job-scan/scripts/mindkey.py list --url https://<instance>/<lang>/default.aspx?VLOCATIONID= [--employer NAME] [--country-code ISO2] [--limit N]
```

- **One GET** of the address the user gave; its guard refuses any other path before sending.
- **The record:**
  - id (the `VID`) and address (the employer's page, never opened), title;
  - posting day, deadline (day);
  - employer and country as the user gave them.
  - The summary is not kept.
- **Exits:**
  - 2: an HTTP error, or no table (a changed page or a challenge).
  - 6: a row without its address, title or deadline.
  - 7: a refused rule, a malformed `--url` or `--country-code`.
  - 8: unreadable rules.
