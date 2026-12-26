# Board adapter — Dice (`www.dice.com`, United States, #2911): a national technology job board whose search page carries its first offers in its React flight data; `dice.py` reads them — **off by default, refused in writing by the publisher, AI named in the terms**

<!-- verified: 2026-12-26 -->

<!-- hosts: www.dice.com -->
<!-- script: dice.py -->
<!-- countries: US -->
<!-- terms-read: forbids-automation · https://www.dice.com/about/terms-and-conditions · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:01:57Z, 1 167 B, md5 25144ed7b46d): `*` refuses `/job`, `/jobs?q*`, `/jobs/dc-*`, `/jobs/djt-*` among others; `Allow: /jobs` reaches `/jobs/q-Technology-jobs` with `certain: True`; no `Crawl-delay`. `/jobs/q-Technology-jobs` (address found by a web search; 2026-12-26 03:53:56Z, 302 590 B, md5 427487443a5d): `jobList.data` holds 20 offers, `meta.totalResults` 57 994, `pageCount` 2 900; 19 in the USA, 1 in Canada; 10 «Direct Hire», 10 «Recruiter». The only list page fetched (Q56); **no adapter run** · 2026-12-26 -->
<!-- witness: the page's own `totalResults` (57 994) printed beside the 20 offers read — a declared sample, not a match · 2026-12-26 -->
<!-- terms: forbids-automation · (aa) · 2026-12-25 -->

## Refused in writing by the publisher

The publisher refuses robots and data mining in its Terms and Conditions, among the things a
user agrees not to do, (aa):

> «Use any robot, spider, site search/retrieval application, or other manual or automatic device
> or process to retrieve, index, "data mine," or in any way reproduce or circumvent the
> navigational structure or presentation of the Site or its contents»

(j) also forbids any device not approved by Dice to navigate, search or store information from the Site, and (k) forbids using the Site or its information to create, train, test, or improve any machine learning, large language or artificial intelligence models.

<https://www.dice.com/about/terms-and-conditions>, read 2026-12-25. No directive of `robots.txt`
repeats it. The board is **off by default**: the adapter sends nothing, not even for
`robots.txt`, until the user writes `boards.dice.terms_acknowledged: true` in their own
`config.yml` (#2273). The warning says the terms name AI (Q48/Q51). Built on one reading of the
list, under the owner's Q56 (2026-12-14).

## What the script reads

`/jobs/q-Technology-jobs`, once. It reads the 20 offers of the first page, ranked by relevance
for «Technology». This is a **declared sample** set against the stated total. The adapter
composes no other page.

- **Each offer becomes one record:** title, company, place, contract, workplace type, salary as
  shown, `posted`, and the address `/job-detail/<guid>` (the guid is the ledger key).
- **Who posted it:** the company is `employer` when `employerType` is «Direct Hire». Otherwise
  it goes to `agency`, because half the first page came from recruiters.
- **Country:** US or CA from `jobLocation.country`, otherwise null.
- No summary is carried. An e-mail address or a telephone number in a title is withheld and
  declared.
- **Partial runs (exit 6):** an offer whose address is not its own detail page, or with no
  title. A page with no `jobList`, or an empty one, is a misreading.
