# NYC DOT gave one towing company two same-day no-bid awards of exactly $1.5M each, $3M total

On 5 August 2026 the NYC Department of Transportation (DOT) gave Breen Brothers Towing two towing contracts on the same day, without competitive bidding. Each was for exactly $1,500,000, the most the city lets an agency spend through this no-bid route. Together they come to $3,000,000, twice that limit, for one service from one company, split only by borough. DOT did the same thing twice in 2024 with outdoor-restaurant demolition work.

## What we found

All records come from NYC Open Data dataset `qyyg-4tf5` (City Record contract award notices). Method for every award below: "M/WBE Noncompetitive Small Purchase", a no-bid route for certified minority- and women-owned businesses.

| Date | Department | Company | Contract PIN | City Record request ID | Amount | Title |
|---|---|---|---|---|---|---|
| 2026-08-05 | Transportation | Breen Brothers Towing | 84126W0074001 | 20260730020 | $1,500,000 | Towing Services for Manhattan, Bronx, & Staten Island |
| 2026-08-05 | Transportation | Breen Brothers Towing | 84126W0075001 | 20260730021 | $1,500,000 | Towing Services for Queens & Brooklyn |
| | | | | | **$3,000,000** | |

The same pattern earlier at DOT, each pair going to one company on one day:

| Date | Company | PINs | Amounts | Total |
|---|---|---|---|---|
| 2024-05-23 | JJWI Inc | 84124W0091001 (Bronx), 84124W0090001 (Queens) | $1,000,000 + $1,000,000 | $2,000,000 |
| 2024-08-21 | JEG Inc | 84124W0092001 (Manhattan), 84124W0093001 (Brooklyn & SI) | $1,000,000 + $1,000,000 | $2,000,000 |

Both 2024 pairs are titled "On-call outdoor restaurant demolition and disposal". Every pair is over the $1.5M limit in force on its date.

The record leaves blank: the contract end date (it equals the start date in the notice), any master agreement number, and the number of vehicles or tows covered.

## What it might suggest

The no-bid M/WBE route has a dollar cap. In this dataset, no such award is above $1,000,000 before March 2024 and none is above $1,500,000 at any time (3,000+ awards), which matches the published limit. NYC Procurement Policy Board Rules section 3-08 (small purchases) bar an agency from breaking up one requirement into smaller purchases to stay under a small-purchase limit. One towing need for all five boroughs, bought from one company on one day as two pieces that each sit exactly at the cap, is the shape that rule is meant to stop. Bought as one $3M purchase, it would have needed a competitive process.

Related lead (separate contracts, same pattern): node `n_01m9jr9v5gbb0c7hmpctvk5b3t`, DOT on-call general construction, 2025-12-17.

## Innocent explanations and what we checked

- **Two different services.** Both titles are "Towing Services"; the only difference is the borough list. Together the two cover all five boroughs. Not ruled in.
- **Duplicate or data-entry error.** The two rows have different PINs, different request IDs, and different titles, and were entered by different DOT contacts. They are two awards, not one row listed twice.
- **The limit was higher.** The monthly maximum for this award method across the whole dataset tops out at exactly $1,500,000 from March 2024 onward. No award of this type exceeds it.
- **Two different companies.** Both records name the same company, Breen Brothers Towing.
- **A competitive DOT towing contract already covers this.** The only earlier DOT towing awards in the dataset are tugboat towing for DOT vessels (Miller's Launch, competitively bid), a different service. We found no earlier competitive DOT road-towing contract. Breen Brothers Towing does hold other city towing work at the Fire Department, Sanitation and Environmental Protection, some of it competitively bid; those are separate agencies with separate limits and do not explain the DOT split.
- **Council or oversight approval for the combined amount.** Not visible in this dataset. Unresolved: a records request to DOT for the procurement file of PINs 84126W0074001 and 84126W0075001 would show whether the split was reviewed.

## Exact evidence

All queries are public, need no login, and select no personal fields. Pinned copies are recorded in `inputs.lock`.

1. DOT no-bid towing and restaurant-demolition awards  
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name,category_description&$where=agency_name%3D%27Transportation%27%20AND%20selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27%20AND%20(upper(short_title)%20like%20%27%25TOWING%25%27%20OR%20upper(short_title)%20like%20%27%25RESTAURANT%25%27)&$order=start_date,request_id`  
   SHA-256 `a2c712197905812e5bb32abdb87a0716fece5c8721b9c222697e97d8f23982e8`
2. Monthly maximum of all no-bid M/WBE awards (shows the limit)  
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=date_trunc_ym(start_date)%20as%20month,max(contract_amount)%20as%20max_amount,count(*)%20as%20awards&$where=selection_method_description%3D%27M/WBE%20Noncompetitive%20Small%20Purchase%27&$group=month&$order=month`  
   SHA-256 `75e42ca1edb85819669af246a129fea9db899a34149a1c4f29103e11c0080929`
3. All Breen awards citywide and all DOT towing awards (checks for an existing contract)  
   `https://data.cityofnewyork.us/resource/qyyg-4tf5.json?$select=request_id,start_date,agency_name,short_title,selection_method_description,pin,contract_amount,vendor_name&$where=upper(vendor_name)%20like%20%27%25BREEN%25%27%20OR%20(agency_name%3D%27Transportation%27%20AND%20upper(short_title)%20like%20%27%25TOWING%25%27)&$order=start_date,request_id`  
   SHA-256 `bcace079dac4a698c78aec172f38fb93efd4a2d5fd63773ea2fce650e15655fe`

To check by hand: open query 1, find the two rows dated 2026-08-05, and add `contract_amount` ($1,500,000 + $1,500,000 = $3,000,000). Open query 2 and confirm no month exceeds $1,500,000.

## Replay

`run.py` reads the pinned files offline, groups DOT no-bid awards by company and date, compares each group's total to the limit in force that month, and writes `result.json`, `transactions.csv` (dated list of every award used) and `chart.svg`. It returns `supported` only if the 2026-08-05 pair is exactly at the limit each and over it combined. Data fetched 2026-12-11.
