# Board adapter — Narodne novine, natječaji za radna mjesta (`narodne-novine.nn.hr`, Croatia): shipped as `narodne_novine.py` — **the official gazette's vacancies, cut out of the PDF of each issue, with the day to apply by when the notice states it**

<!-- verified: 2026-12-10 -->

<!-- hosts: narodne-novine.nn.hr -->
<!-- script: narodne_novine.py -->
<!-- countries: HR -->
<!-- terms-read: none-found · https://narodne-novine.nn.hr/ · 2026-12-10 -->
<!-- content: measured · **`narodne_novine.py list --issues 4`, 2026-12-10 21:16:20–21:16:41Z, exit 6: issues 139, 140 and 142 of 2026, 284 notices read, 243 emitted, 20 open to civil servants only, 17 cancellations, 1 correction, 1 past its day, 2 unreadable; issue 141 has no vacancies** · 2026-12-10 -->
<!-- witness: 99 notice numbers counted by hand in issue 142 the same day, and 99 found by the script, the first of them the end of the section before · 2026-12-10 -->

**What it is:** the advertisement part of Croatia's official gazette: schools, towns, hospitals, universities, courts, ministries.

**The rules:** `robots.txt` refuses the site's search of adverts (`kategorija=3`) and one old issue. The home page, which
links the issues, and their PDF are open. A run reads the home page and one PDF an issue, 5 s apart.

**The terms:** only instructions for use are linked; no terms were found on 2026-12-10.

## Private people are named in the same file

Court notices follow the vacancies. **Only the section «Natječaji za radna mjesta» is cut into notices, and when the
heading that ends it is not recognised, the whole issue is left out** and the run line says so. Inside a vacancy, the
office that signs is often followed by a name («v. d. ravnateljica …»): `issued_by` is given only when the words look like
a body, and is null otherwise (82 of 243 on the day of the measure). Nothing is written to disk.

## The row

- `title`: the subject of the notice, from «za …»; cut at 200 characters.
- `issued_by`: as printed, so often in the genitive («Upravnog odjela … Grada Crikvenice»), or null.
- `kind`: `competition`, or **`state-portal`: a short notice that the full text is on `selekcija.gov.hr`. Never add these to
  the count of `csz-hr.md`.**
- `closes`: worked out from «N dana od objave». **Null means that the notice does not say it in those words, not that it is
  open**: 25 of 243 on the day of the measure. Open those first.
- `url`: the PDF of the issue, at the page where the notice starts. The same page can hold several notices: look for the
  number in `id`.

**Counted, never emitted:** cancellations, corrections, and «interni oglas», reserved to people already in the civil service.

**What is not known:** one notice can open several posts, and the gazette states no total.

**Options:** `--issues` (6 by default, about two weeks; 10 at most; an issue older than 30 days is not read), `--issue
2026/142`, `--word`.

**The reader:** the PDF has no field and is set in three columns whose margin moves from a left page to a right page. The
columns are measured on each page. The PDF objects are read by `employmentgovsc.py`.

**Never emitted:** the text, a name, a contact.
