# Board adapter — PSC e-recruitment (`erecruitment.psc.gov.zw`, Zimbabwe): the Public Service Commission's own list — shipped as `psc_zw.py`, **5 stated, 5 emitted on 2026-12-10, 2 of them open to government employees only**

<!-- verified: 2026-12-10 -->

<!-- hosts: erecruitment.psc.gov.zw -->
<!-- script: psc_zw.py -->
<!-- countries: ZW -->
<!-- terms-read: no-clause · https://erecruitment.psc.gov.zw/terms-conditions · 2026-12-10 -->
<!-- content: measured · **`psc_zw.py list`, 2026-12-10 07:21:44–07:21:56Z, exit 0: 1 list page, 5 vacancies listed, the list states 5, equal; 5 emitted, 2 of them «Government Employees Only»; 0 past their deadline, 0 not read.** Deadlines 2026-12-10 → 2027-01-13 · 2026-12-10 -->
<!-- witness: the list's own «Showing 1 - 5 of 5» against the vacancies read — equal on 2026-12-10 · 2026-12-10 -->

**The rules:** `User-agent: *` with an empty `Disallow:`. Nothing is refused.

**The route:** the root page `/` is the list, rendered on the server. A card says «Closes Jan 13» with no
year, so each vacancy page is opened once for «Application Deadline January 13, 2027», the Ref and the
«Vacancy No». No pager was written that day; if the list writes `?page=2`, the adapter follows it.

**`internal_only` is a field, never a filter.** «Government Employees Only» means the post is open only to
people the Government of Zimbabwe already employs, checked by their EC Number. The user decides.

**What is emitted:** every vacancy the list shows whose deadline is today or later. One without a readable
deadline would be emitted with `closes` null and counted. The text of the vacancy is counted, not copied.

**Never used:** `/login`, `/register`, the search form and its CSRF token, «Sign in to Apply». Applying
needs an account. Old vacancy pages stay readable (`/jobs/197`, closed in August 2026); they are not read.

**Not established:** what the list looks like with more than one page, or with none.
