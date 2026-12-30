---
story_id: indlaansrente-eu-2026
status: klar-til-review
dato: 2026-12-30
emne: økonomi
forfatter: Muse
editions: [at, be, bg, hr, cy, cz, dk, ee, fi, fr, de, el, hu, ie, it, lv, lt, lu, mt, nl, pl, pt, ro, sk, si, es, se]
illustration: /billeder/indlaansrente-2026-eu.svg
illustration_alt: "Søjlediagram: ECB-indlånsrente 2,75 procent og de seks ikke-eurolandes centralbankrenter ved udgangen af 2026"
api:
  katalog: "https://api.europaposten.dk/v1/catalog"
  ecb_mart: "https://api.europaposten.dk/v1/marts/eu_macro_panel?preview=true"
  nationale_renter: "Under indhentning til API'et, se issue #516 (Freebuff). Indtil da er værdierne nedenfor hentet direkte fra de primære kilder og skal erstattes af API-data, når pipelinen er udvidet."
---

# The deposit rate at the end of 2026

## Shared facts

- The ECB deposit facility rate ends 2026 at **2.75 %**, effective 23 December 2026. It was raised in three steps during the year: 2.25 % from 17 June, 2.50 % from 16 September and 2.75 % from 23 December 2026, after 2.00 % since 11 June 2025. The main refinancing rate is 2.90 % and the marginal lending rate 3.15 %.
- The 21 euro countries share the ECB rate. Bulgaria adopted the euro on 1 January 2026 and is therefore covered by the ECB rate for the whole year.
- The six EU countries outside the euro have their own central-bank rates at year-end (see table). Romania is highest at 6.50 %, Sweden lowest at 2.00 %.
- Denmark's rate of 2.35 % (from 18 December 2026) sits 0.40 percentage points below the ECB deposit rate, consistent with the krone's fixed exchange-rate policy.

## API data (api.europaposten.dk / api.theeuropost.eu)

ECB series are available in the API catalogue (`ecb_fm`, and `ecb_policy_rate` in the `eu_macro_panel` mart). National central-bank rates for the six non-euro countries are not yet in the catalogue; extending the pipeline is requested in issue #516 to Freebuff. The table below is the dataset the articles and the chart are built from, with primary sources, and is the exact payload that must land in the API.

| country | central_bank | rate_type | value_pct | valid_from | source |
|---|---|---|---:|---|---|
| euro area (21) | ECB | deposit facility | 2.75 | 2026-12-23 | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html |
| dk | Danmarks Nationalbank | certificates of deposit / discount | 2.35 | 2026-12-18 | https://www.nationalbanken.dk/en |
| se | Sveriges Riksbank | policy rate | 2.00 | 2026-12-23 | https://www.riksbank.se/en-gb/ |
| cz | Česká národní banka | 2W repo | 4.00 | 2026-12-30 | https://www.cnb.cz/en/ |
| pl | Narodowy Bank Polski | reference (deposit 3.25) | 3.75 | 2026-12-30 | https://nbp.pl/en/ |
| hu | Magyar Nemzeti Bank | base rate | 5.50 | 2026-08-26 | https://www.mnb.hu/en |
| ro | Banca Națională a României | monetary policy (deposit facility 5.50) | 6.50 | 2024-08-08 | https://www.bnr.ro/en |

## Local angle per edition

Euro editions: what 2.75 % means for savers and borrowers at home, and that the rate rose during 2026 rather than falling. Non-euro editions: the national rate first, then the gap to the ECB. Bulgaria: first year-end inside the euro.

## Chart

`/billeder/indlaansrente-2026-eu.svg` — bar chart built from the table above.
