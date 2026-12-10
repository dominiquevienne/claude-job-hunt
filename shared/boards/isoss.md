# Board measurement — ISoSS, služební místa (`portal.isoss.gov.cz`, Czechia): the State service's vacancy portal — **181 vacancies stated and read in a real tab, 10 at a time, with their closing dates**

<!-- verified: 2026-12-10 -->

<!-- hosts: portal.isoss.gov.cz -->
<!-- script: none -->
<!-- countries: CZ -->
<!-- terms-read: unreadable · https://portal.isoss.gov.cz/ · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:13:03 then 08:14:20 UTC: the home page's button «Najít volné pozice» opens the list, «Našli jsme 181 nabídek»; 10 cards on the first view, each with the office, the pay grade, the place and «Žádosti do dne» (the closing date)** · 2026-12-10 -->
<!-- content: indeterminate · **`/` (200, 25 499 B, 07:23:15 UTC) is an Angular shell with 0 vacancies in its HTML; its rules file answers 403 (an absence of rules, not certain). No data address was looked for** · 2026-12-10 -->
<!-- witness: none — nothing but the shell was read · 2026-12-10 -->
<!-- route: browser · 181 · 2026-12-10 -->

**The terms were not read**, 2026-12-10: No answer to our client, and a tab never finished loading. Read them before any script.

**What it is:** The portal where the Czech State service publishes its selection procedures. The Ministry of the Interior's page on vacancies links it.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- The next measure is one real tab: does the list display, without a sign-in or a visible challenge?

## The tab of 2026-12-10

**The recipe.** Open `/`, click «Najít volné pozice», read the cards, use the list's own pager. No sign-in and no challenge.
Scrolling does not add cards. The list offers exports (PDF, DOCX, XLSX): not used, not measured.
«Přihlášení» is for the offices: never clicked.

**Ticket:** #2125 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
