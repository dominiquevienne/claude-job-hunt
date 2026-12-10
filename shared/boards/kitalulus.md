# Board adapter — KitaLulus (`www.kitalulus.com`, Indonesia): a national board — **30 adverts a list page, the first page and 35 provinces, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.kitalulus.com -->
<!-- script: kitalulus.py -->
<!-- countries: ID -->
<!-- terms-read: personal-use · https://id.kitalulus.com/syarat-dan-ketentuan · 2026-12-10 -->
<!-- content: measured · **`kitalulus.py list`, exit 0: 1 list page, 30 adverts, 29 emitted, 1 «Misi Seru» task set aside; the page of DKI Jakarta gave 30, of which 4 were on the first page** · 2026-12-10 -->
<!-- witness: the page states only a floor, «100+»; the whole board is never read · 2026-12-10 -->

**What it is:** An Indonesian board.

**The terms**, read on 2026-12-10 at 18:10Z: «Pengguna tidak boleh mereproduksi, memodifikasi, menyalin atau mendistribusikan atau menggunakan untuk tujuan komersial hal apa pun di Layanan, tanpa izin tertulis dari KitaLulus». No robot is named. Read for one user’s own search; keep the link and the facts, not the text of the advert.

```
kitalulus.py provinces
kitalulus.py list [--in PROVINCE | --all] [--max-age DAYS]
```

- **A list page gives 30 adverts and links no page 2.** The sitemap names one page for each of the 35 provinces: `--in` reads those
  named, `--all` reads the first page and the 35, about 1 000 requests. `--all` was not run. **Never the whole board.**
- **The dates are on the advert only**, so each one listed is opened: `datePosted` and `validThrough`.
- **The sitemap's advert files are not used**: they mix open and closed adverts, and their `lastmod` is one value per file.
- «Misi Seru» tasks are paid by the task through the app: counted, never emitted. Promoted adverts come first and carry `promoted`.

**Ticket:** #2170.

**Never:** an account, a CV or a job-seeker section, a contact.
