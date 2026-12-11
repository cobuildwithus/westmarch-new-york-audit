# NYC DOT split one construction job into three same-day no-bid awards of exactly $1.5M each

On December 17, 2025, New York City's Department of Transportation (DOT) gave out three no-bid contracts for the same service, "on-call general construction," one per group of boroughs. Each one is for exactly $1,500,000, which is the most the city lets an agency award through this no-bid route. Together they total $4.5 million, and one company, Innovative Construction & Management Co., Inc., got two of the three ($3 million, twice the per-award limit). In February 2024 DOT bought the same service from the same company as one award, and that award also sat exactly at the limit in force then ($1,000,000).

## What we found

Source: NYC Open Data, "Recent Contract Awards" (City Record notices), dataset `qyyg-4tf5`.

| Date | City Record request ID | Contract PIN | Company | Title | Amount |
|---|---|---|---|---|---|
| 2024-02-01 | 20240126107 | 84124W0017001 | Innovative Construction & Management Co. Inc. | On-call general construction repair services | $1,000,000 |
| 2025-12-17 | 20251211018 | 84126W0009001 | Innovative Construction & Management Co., Inc. | On-call general construction services – Brooklyn & Staten Island | $1,500,000 |
| 2025-12-17 | 20251211019 | 84126W0010001 | Art2Live Interior Architecture and Design | On-call general construction services – Queens | $1,500,000 |
| 2025-12-17 | 20251211020 | 84126W0011001 | Innovative Construction & Management Co., Inc. | On-call general construction services – Manhattan & Bronx | $1,500,000 |

- All four are listed under the method "M/WBE Noncompetitive Small Purchase": a city agency may hire a certified minority- or women-owned business without taking bids, up to a dollar limit per purchase.
- December 17, 2025 total: **$4,500,000**. Innovative Construction & Management: **$3,000,000** across two awards.
- The record leaves blank the start and end dates of the work, the scope of each borough piece, and how much has been paid so far. The amounts are contract maximums, not payments.

## What it might suggest

- **The no-bid limit is $1.5 million per award.** The data itself shows it: across every no-bid M/WBE award in the dataset, none exceeds $1,000,000 before March 1, 2024, and none exceeds $1,500,000 after that date (pinned queries 2 and 3). The city's Procurement Policy Board (PPB) Rules, Section 3-08 (small purchases), set this limit.
- **Splitting one need into pieces to stay under a limit is not allowed.** Small-purchase rules forbid dividing one requirement into smaller purchases to avoid competitive bidding. A single citywide on-call construction job worth $4.5 million would normally need competitive bids. Here it appears as three same-day pieces, each exactly at the cap, with two going to the same company.
- We could not download the rule text itself (the online code library refused automated access). A reader should confirm the exact wording of PPB Rules §3-08 before relying on it.

## Innocent explanations, and what we checked

1. **Agencies often split citywide service work by borough.** This is a real practice: for example, the Fire Department has bought overhead-door repair by borough group since 2017, through competitive bids. But DOT's own earlier purchase of this service (Feb 2024, PIN 84124W0017001) was one unsplit award. We found no earlier DOT on-call general construction award split by borough (pinned query 1 lists every DOT award with "general construction" in the title).
2. **Three different needs that just happened to be signed the same day.** Possible, but all three have the same title, same date, consecutive request IDs (…018, …019, …020) and consecutive PINs (…W0009001 to …W0011001), and each is exactly at the cap rather than at an estimated cost. Not resolved; DOT's procurement file would settle it.
3. **A bigger competitive contract covers this work and these are extras.** We found no competitively bid DOT on-call general construction contract in the dataset (query 1).
4. **The limit was different when the award was made.** The $1.5M limit was already in effect by March 2024, more than a year before December 2025. The 2024 award ($1M) also equaled the limit in force at its date.
5. **The amounts are maximums and may never be fully spent.** True. This lead is about how the work was awarded without bids, not about money paid. Payments can be checked on Checkbook NYC (https://www.checkbooknyc.com/) using the PINs above; we did not do that here.

## Exact evidence (replayable)

All inputs are pinned in `inputs.lock` and replayed offline by `run.py`.

1. DOT "general construction" awards (all years)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name,category_description&$where=agency_name%3D%27Transportation%27%20AND%20upper(short_title)%20like%20%27%25GENERAL%20CONSTRUCTION%25%27&$order=start_date,request_id`
   SHA-256 `a72b15c2ea93b93596b598809bbd1ef9253f0315e3323dc55091f27dcfa3033b`
2. Largest no-bid M/WBE award per year (2023: $1.0M; 2024–2026: $1.5M)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=date_extract_y(start_date)%20as%20year,max(contract_amount)%20as%20max_amount,count(*)%20as%20awards&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27&$group=year&$order=year`
   SHA-256 `6078a6589e0a60d368c6a13c8b198dbb3fd61543664a4f7050cbfc28d17df66c`
3. First no-bid M/WBE award over $1M (2024-03-01)
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=min(start_date)%20as%20first_award_over_1m&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27%20AND%20contract_amount%3E1000000`
   SHA-256 `dc6f33f3a125d08a563c284f20ea796ed34c64b8edf9bdb68d1e45979b788edd`

Data pulled 2026-12-11. Outputs: `result.json` (totals and checks), `transactions.csv` (the four awards), `chart.svg`.

**To check by hand:** open query 1 in a browser, find the three rows dated 2025-12-17, and add the `contract_amount` values: 1,500,000 × 3 = 4,500,000.

**Cheapest independent test:** ask DOT (FOIL, https://a860-openrecords.nyc.gov/) for the procurement files of PINs 84126W0009001, 84126W0010001 and 84126W0011001, including the written reason for splitting by borough and the cost estimate for each.

No individual people are named in this entry; only companies, the city agency and public record IDs.
