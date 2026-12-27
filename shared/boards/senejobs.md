# Board adapter — SeneJobs (`www.senejobs.com`, Senegal, #2922): a small board with no page of all offers; `senejobs.py` reads every category page its index links — **near-empty when measured**

<!-- verified: 2026-12-26 -->

<!-- hosts: www.senejobs.com -->
<!-- script: senejobs.py -->
<!-- countries: SN -->
<!-- terms-read: no-clause · https://senejobs.com/condition-d-utilisation.html · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:11:39Z, 196 B): HTTP 404, no rules with certainty. `/recherche-par-categories.html` (2026-12-26 02:23:09Z, 15 821 B, md5 46466c462e40): 16 categories, no counts, no offer. `categorie-service-commercial-vente-3.html` (2026-12-26 03:23:18Z, 20 020 B, md5 6926f5589dea): **1** offer (published 2026-10-21, Dakar, «Prestataire») against its «Localité» facet «Dakar (1)». The home page read on 2026-12-25 for the terms showed one offer. **Low volume, declared** (pilot, Q-f, 2026-12-26). **No adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — the category page's «Localité» facet count against its cards · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Sénégal named it «à
construire», with no card and no issue. **The board is near-empty.** The category read held one
offer, two months old. The pilot ruled (Q-f, 2026-12-26) to build the adapter anyway and say so
here.

## What the script reads

`/recherche-par-categories.html`, then every top-level category page it links (16 on
2026-12-26). A run makes 17 requests, paced at 2 s. Sub-categories hold the same offers and are
not read.

- **Each `job-wrap` card becomes one record:** title, the link `emploi-<slug>-<id>.html` (the
  id is the ledger key), `posted` («Publié le»), the place and the contract. Each offer is kept
  once across categories.
- No company is on the card, so `employer` is null. The description excerpt is not carried. An
  e-mail address or a telephone number in a title is withheld and declared.
- **Partial runs (exit 6):** a category page that fails, a card with no link or no title, or a
  page whose cards fall short of its own «Localité» counts. An index with no category is a
  misreading.

## Terms of use

*Read 2026-12-25 17:27:38Z* on `/condition-d-utilisation.html`, linked from the home page's
footer: account and service terms, with no clause on automated access. The result is
`no-clause`.
