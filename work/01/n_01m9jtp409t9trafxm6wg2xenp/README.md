# NYC Law Department gave one process-server company two same-day no-bid awards totaling $2.5M, over the $1.5M no-bid limit

On September 26, 2024, the New York City Law Department gave IREDE Process Servers Inc. two no-bid contracts on the same day, both for its Operations Division: $1,500,000 for serving legal papers and $999,980.40 for "court related clerical services." Together that is $2,499,980.40. The no-bid route used here allows at most $1,500,000 per purchase, so the pair is about $1 million over what one no-bid award could cover. The two notices have back-to-back City Record request numbers and back-to-back contract numbers.

## What we found

Source: NYC Open Data, "Recent Contract Awards" (City Record notices), dataset `qyyg-4tf5`.

| Date | City Record request ID | Contract PIN | Internal PIN in notice | Company | Title | Amount |
|---|---|---|---|---|---|---|
| 2024-09-26 | 20240919124 | 02524W0003001 | 02524X003605 | IREDE Process Servers Inc | Court Related Clerical Services ("On behalf of the Operations Division") | $999,980.40 |
| 2024-09-26 | 20240919125 | 02524W0004001 | 02524X003651 | IREDE Process Servers Inc | Service of Legal Process and Legal Papers on behalf of Operations Division | $1,500,000.00 |

- Both are listed under the method "M/WBE Noncompetitive Small Purchase": a city agency may hire a certified minority- or women-owned business without taking bids, up to a dollar limit per purchase.
- Total to one company on one day: **$2,499,980.40**. One award sits exactly at the $1.5M limit.
- Outside DOT (already covered by two other leads), this is the only same-day, same-company pair of these no-bid awards in the whole dataset that adds up to more than $1.5M, once a Sanitation duplicate notice is removed (the Sanitation pair on 2023-08-08 is the same PIN listed twice, so it is one award, not two).
- The record leaves blank: the work period, the cost estimate, and how much has been paid. The amounts are contract maximums, not payments.

## What it might suggest

- **The no-bid limit was $1.5 million per award on that date.** The data shows it: across every no-bid M/WBE award in the dataset, none is above $1,000,000 before March 1, 2024, and none is above $1,500,000 at any time (pinned queries 4 and 5). The limit comes from the city's Procurement Policy Board (PPB) Rules, Section 3-08.
- **Splitting one need into pieces to stay under a limit is not allowed.** Small-purchase rules forbid dividing one requirement into smaller purchases to avoid competitive bidding. Serving court papers and court-related clerical work for the same division, bought from the same process-serving firm on the same day, could be one $2.5M requirement. At $2.5M it would normally need competitive bids.
- We did not download the rule text itself. A reader should confirm the exact wording of PPB Rules §3-08 before relying on it.

## Innocent explanations, and what we checked

1. **These are two different services.** This is the strongest innocent reading: the titles differ ("clerical services" vs. "service of legal process"), and each notice cites a different internal requisition number (02524X003605 vs. 02524X003651). If the Law Department treated them as separate needs, each could legally be its own small purchase. Against it: same company, same division, same day, consecutive request and contract numbers, and both tasks are court-paperwork work done by a process server. Not resolved; the procurement files would settle it.
2. **A competitively bid Law Department contract already covers this work.** We found none. Every Law Department award in the dataset to this company, and every Law Department award with "process," "clerical" or "legal papers" in the title, is one of these two (pinned query 3; title search done while investigating). The dataset's Law Department coverage is thin (133 notices since 2005), so an older contract could be missing.
3. **The company's other city contract is the same job.** IREDE holds Department of Social Services contracts for serving summonses outside NYC, awarded by competitive sealed bids in 2019 and renewed in 2023 (pinned query 3). Those belong to a different agency and do not cover Law Department work.
4. **The limit was different on that date.** The $1.5M limit was in effect from March 2024, six months before these awards. Even under it, the pair exceeds it by $999,980.40.
5. **The amounts are maximums and may never be fully spent.** True. This lead is about how the work was awarded without bids, not about money paid. Payments can be looked up on Checkbook NYC (https://www.checkbooknyc.com/) by company name; we did not do that here.

## Exact evidence (replayable)

All inputs are pinned in `inputs.lock` and replayed offline by `run.py` (`westmarch check` passes). No personal fields (contacts, addresses) are selected.

1. The two award notices
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name,category_description,additional_description_1&$where=request_id%20in(%2720240919124%27,%2720240919125%27)&$order=request_id`
   SHA-256 `c8a238614d7b21de7e7da45d0462a2465072fe8aea87c86e5acf45850b505de2`
2. Every Law Department no-bid M/WBE award (8 rows)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name&$where=agency_name%3D%27Law%20Department%27%20AND%20selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27&$order=start_date,request_id`
   SHA-256 `a7f2c135785acfd99f728535a6ec4b6bd49fab094d54cbb622d37078ba1311a2`
3. Every city award to the company, all agencies
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name&$where=upper(vendor_name)%20like%20%27%25IREDE%25%27&$order=start_date,request_id`
   SHA-256 `07eb60c010d07f057390835861a654f1e48629d572b5b1fa9af4e2ea2d42b73a`
4. Largest no-bid M/WBE award per year (2023: $1.0M; 2024–2026: $1.5M)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=date_extract_y(start_date)%20as%20year,max(contract_amount)%20as%20max_amount,count(*)%20as%20awards&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27&$group=year&$order=year`
   SHA-256 `6078a6589e0a60d368c6a13c8b198dbb3fd61543664a4f7050cbfc28d17df66c`
5. First no-bid M/WBE award over $1M (2024-03-01)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=min(start_date)%20as%20first_award_over_1m&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27%20AND%20contract_amount%3E1000000`
   SHA-256 `dc6f33f3a125d08a563c284f20ea796ed34c64b8edf9bdb68d1e45979b788edd`
6. Every agency + company + day where these no-bid awards add up to more than $1.5M
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=agency_name,vendor_name,date_trunc_ymd(start_date)%20as%20day,count(*)%20as%20n,sum(contract_amount)%20as%20total&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27&$group=agency_name,vendor_name,day&$having=sum(contract_amount)%3E1500000&$order=total%20DESC`
   SHA-256 `c3414cfe064acb34b4efe15287e151c02dd66ca7fcba4a5f03b61fae282030c6`

Data pulled 2026-12-11. Outputs: `result.json` (totals and checks), `transactions.csv` (all 8 Law Department no-bid M/WBE awards), `chart.svg`.

**To check by hand:** open query 1 in a browser and add the two `contract_amount` values: 999,980.40 + 1,500,000 = 2,499,980.40.

**Cheapest independent test:** ask the Law Department (FOIL, https://a860-openrecords.nyc.gov/) for the procurement files of PINs 02524W0003001 and 02524W0004001, including the cost estimate and any written reason for buying them as two separate purchases.

Related: n_01m9jr9v5gbb0c7hmpctvk5b3t and n_01m9jrq3k7knbcnjb6jbf8rmqd (same pattern at DOT).

No individual people are named in this entry; only a company, the city agency and public record IDs.
