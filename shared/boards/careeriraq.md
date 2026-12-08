# Board measurement — CareerIraq (`careeriraq.com`, Iraq): the page reads its feed from a Supabase project with the anonymous key in its bundle — the owner's decision is awaited before anything is sent (#1797)

<!-- verified: 2026-12-08 -->

<!-- hosts: careeriraq.com -->
<!-- script: none -->
<!-- countries: IQ -->
<!-- content: indeterminate · **1 bundle of 522 239 B read, 1 data call found, 0 sent**: the «Jobs feed» of `/` (37 783 B, Vite) is `GET https://<project>.supabase.co/rest/v1/jobs?select=title,location,salary_min,salary_max,currency,poster_name,…` with the project's anonymous key, embedded once in `/assets/index-YNbCP7PB.js`. The rules (160 B) give `*` `Allow: /`. Nothing was sent to Supabase: the owner's decision on that key is asked (#1797) · 2026-12-08 -->
<!-- witness: none read — the feed is the only source of adverts and it was not called · 2026-12-08 -->

**What is established:**
- CareerIraq is named by the `jobsiniraq.github.io` directory (see `iraq-hosts.md`). Its
  site is open to every client.
- The board's adverts exist only in the Supabase table the page reads in the browser. The
  HTML carries none.

**What is not established:** the volume, which only the feed would give.

**The question** is the one Nortempo raised (#1025, owner's Q17): reading the feed the way
the page does, with a key re-read from the public bundle on every run and never written. It
goes to the owner through the pilot. Until then the card stays indeterminate.
