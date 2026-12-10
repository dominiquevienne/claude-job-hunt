# Board adapter — Wazaeef Plus (`wazaeef.com`, Kuwait, Qatar, Oman): an Arabic board with country editions — **0 open on 2026-12-10: its newest advert is of 2026-09-16**

<!-- verified: 2026-12-10 -->

<!-- hosts: wazaeef.com -->
<!-- script: wazaeef.py -->
<!-- countries: KW QA OM -->
<!-- terms-read: no-clause · https://wazaeef.com/terms/ · 2026-12-10 -->
<!-- content: measured · **`wazaeef.py list --country KW|QA|OM`, three runs, exit 0 each: 20 adverts read of the 287, 744 and 239 the lists state, 0 emitted, the newest of each country posted 2026-09-16, past the 60-day limit** · 2026-12-10 -->
<!-- witness: the totals the three lists state, 287, 744 and 239: every advert still listed, not the open ones · 2026-12-10 -->

**What it is:** an Arabic jobs site with six editions that republishes employers' adverts. The Saudi, Emirati and Bahraini editions were not read.

**The terms**, read at 13:48Z. The user agrees not to do the following:

> «كشط أو زحف أو حصاد أو استخراج منهجي لمحتوى الموقع بأي وسيلة آلية تتجاوز ما هو مصرَّح به في ملف robots.txt»

Our translation: scraping, crawling, harvesting or systematic extraction of the site's content by any automated means **that goes beyond
what is authorised in the robots.txt file**. The clause sends back to the rules, and the rules open: `Allow: /`, then «AI crawlers —
explicitly allowed», ClaudeBot among them. It is therefore read as a permission inside those rules, not as a refusal, and the script
stays strictly inside them. `/search`, `/*/data/` and the forms are refused and never asked. The same article forbids reproducing
the content for commercial ends: no text is emitted.

```
wazaeef.py list --country KW|QA|OM [--max-age DAYS]
```

- **The cards do carry a date**, in `data-job-posted`; the page shows only «2 months ago». The list is newest first, so one page says
  whether the board lives. The run emits again the day the site does.
- **«ربما تم شغل هذه الوظيفة»** (this post may have been filled) was on the three adverts opened. A recent advert is opened for that
  sentence, and counted apart when it carries it.
- **Salaries are the site's own estimates**: never emitted. `title` is its translation, `title_original` the employer's.

**Ticket:** #2236.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
