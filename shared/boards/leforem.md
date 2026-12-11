# Board adapter — Le Forem (`www.leforem.be`, Belgium): shipped as `leforem.py` — Wallonia's public employment service publishes its offers as open data on `www.odwb.be`, whose rules refuse `/api/`, so the export is read **only under the user's own `boards.leforem.override_robots: true`**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.leforem.be, leforem.be, www.odwb.be -->
<!-- script: leforem.py -->
<!-- route: http -->
<!-- countries: BE -->
<!-- terms-read: no-clause · https://www.leforem.be/conditions-d-utilisation.html · 2026-12-11 -->
<!-- content: indeterminate · **refused by the rules on our path: `/robots.txt` read and certain (200, 2 035 B, 2026-12-09 06:23:10 UTC); `Claude-User` is not named and falls under `*`, which refuses `/recherche-offres/` and `/HotJob/`; the search `/recherche-offres/resultat-recherche-offre` and the ads `/recherche-offres/offre-detail/<n>` are both under it; the declared sitemaps list no offer** — nothing of the inventory was read · 2026-12-09 -->
<!-- witness: none — the rules refuse the list · 2026-12-09 -->

## 2026-12-10 — the adapter (#1877)

**Le Forem publishes its offers as open data.** `www.leforem.be/open-data.html` says it puts all the job
offers it distributes on odwb.be, free to reuse. The dataset's page gives the licence, **CC BY-SA 4.0**,
and names the JSON export. **The source must be credited:** every record carries `attribution`, and the
run line repeats it.

**The export is refused in writing.** `www.odwb.be/robots.txt` writes `Disallow: /api/` for `*`, and the
export is under `/api/`. Owner, 2026-12-10 (Q39): «&nbsp;le plugin doit offrir à l'utilisateur la
possibilité de passer outre mais doit lui afficher un disclaimer&nbsp;».

- **Without the key**, `leforem.py` requests nothing and exits 7, naming the rule and the line to write:

```yaml
boards:
  leforem:
    enabled: true
    override_robots: true    # the user's line, in the user's name
```

- **With it**, one request for the whole export. The crossing is printed on every run and repeated in the
  scan report. The first refusal (401, 403, 429) stops the run. `--limit N` is the export's own
  documented `limit`: its first N rows, not N emitted adverts.
- Le Forem's own search and adverts, under `/recherche-offres/`, are refused too and never requested. An
  advert's `url` points there, as the data gives it, for the user to open.

**What was read, once.** The owner allowed one single read (Q45, «&nbsp;45: b&nbsp;»): 2026-12-10 08:08:52Z,
the export's first 2 000 rows, 2 150 175 B. The names, types and fill of the fields were noted and the
body was deleted. The adapter itself has never run against the live address.

| Field | Filled, of 2 000 | What it is |
|---|---|---|
| `numerooffreforem`, `titreoffre`, `nomemployeur`, `url` | 100 % | id (2 000 distinct), title, employer, address on leforem.be |
| `datedebutdiffusion`, `datefindiffusion` | 100 % | published, and the end date that closes an advert |
| `typecontrat`, `regimetravail`, `nombrepostes`, `metier`, `secteurs` | 100 % | contract, working time, positions, occupation, sectors |
| `lieuxtravailregion`, `lieuxtravailregionnuts` | 100 % | region and NUTS codes, from which the country comes |
| `lieuxtravaillocalite`, `lieuxtravailcodepostal` | 86.7 % | town and postal code, where the work is |
| `langues` | 62.8 % | languages asked for |
| `niveauxetudes`, `permisdeconduire`, `experiencerequise` | 45.5 %, 32.0 %, 1.7 % | education, driving licence, experience |
| `source` | 100 % | who filed the advert: 173 on Le Forem itself, 1 827 from partners (Jobat 979, Accent Job 172, StepStone 134…) |

- `aggregated_from` names the partner, and is null for an advert filed on Le Forem itself. Nothing is
  de-duplicated: some of these adverts are also on boards this plugin reads directly.
- **No field holds a contact**, and no e-mail was found in the 2 000 rows. One written in a title or an
  employer's name would be withheld and declared. `referenceexterne`, the partner's own number, is not
  emitted.
- **Not known:** how many rows the whole export holds (it states no total), and how fresh it is beyond
  those rows, 233 of which were published on the day of the read.

---

**Measured 2026-12-09 for Belgium's level 3; issue #1877.** The address comes from search
results on `leforem.be`; nothing was composed. `leforem.be` redirects to `www.leforem.be`,
and both serve the same rules file.

**The rules** name groups for several AI clients. `PerplexityBot`, `ChatGPT-User` and
`Claude-Web` are allowed `/` except `/recherche-offres/`, `/HotJob/` and a few others;
`GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot` and `Bytespider` are refused `/`; `*` is
refused `/recherche-offres/` and `/HotJob/`. Whatever the client, the offers are withheld.

**What was read:** `/citoyens/offres-emploi.html` and `/citoyens/jobs-a-la-une.html` are
allowed and only link into `/recherche-offres/`. `/sitemap.xml` lists pages about the
service, trades and training, and no offer.

**Where it stands:** a `Disallow` read on our path blocks every route, the browser included;
only `override_robots`, set by the user, would open it. (Since 2026-12-10 the open-data export above is the route instead.) Le Forem's search also shows VDAB's
and Actiris's offers, and those two are read directly (`vdab.md`, `actiris.md`), so what stays
out of reach is Wallonia's own inventory.

## What the terms of use say

Read on 2026-12-11, at the address in this card's header: the words for robots, extraction, copying, penalties and artificial intelligence were searched, then their paragraphs read.

They govern the online services and the account. The user undertakes to use the tools «de manière raisonnable et non
détournée de leur finalité» (reasonably, and for their purpose). Nothing on copying or on robots.
