import csv
import json
import re
from pathlib import Path

NO_BID_METHOD = "M/WBE Noncompetitive Small Purchase"
AGENCY = "Law Department"
VENDOR_MARK = "IREDE"
AWARD_DATE = "2024-09-26"

manifest = json.loads(Path("/inputs/manifest.json").read_text())


def load(marker):
    for item in manifest:
        if marker in item["canonicalId"]:
            return json.loads(Path(item["path"]).read_text())
    raise SystemExit(f"missing input: {marker}")


pair_records = load("request_id%20in(")
law_nobid = load("agency_name%3D%27Law%20Department%27")
vendor_history = load("like%20%27%25IREDE")
yearly_max = load("max(contract_amount)")
first_over_1m = load("first_award_over_1m")[0]["first_award_over_1m"][:10]
same_day_groups = load("$having=")

cap_in_force = max(float(r["max_amount"]) for r in yearly_max if r["year"] == AWARD_DATE[:4])
pair = [r for r in pair_records
        if r["agency_name"] == AGENCY and r["start_date"].startswith(AWARD_DATE)
        and r["selection_method_description"] == NO_BID_METHOD and VENDOR_MARK in r["vendor_name"].upper()]
pair_pins = {r["pin"] for r in pair}
pair_total = sum(float(r["contract_amount"]) for r in pair)
request_ids = sorted(int(r["request_id"]) for r in pair)
consecutive_ids = request_ids == list(range(request_ids[0], request_ids[0] + len(request_ids)))
same_division = all("Operations Division" in r.get("additional_description_1", "") for r in pair)
supported = len(pair_pins) >= 2 and pair_total > cap_in_force and AWARD_DATE > first_over_1m

prior_law_process_awards = [r for r in vendor_history
                            if r["agency_name"] == AGENCY and r["start_date"][:10] < AWARD_DATE]
non_dot_groups = [g for g in same_day_groups if g["agency_name"] != "Transportation"]

out = Path("/out")
with (out / "transactions.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["request_id", "date", "agency", "pin", "vendor", "method", "amount_usd", "title"])
    for r in law_nobid:
        w.writerow([r["request_id"], r["start_date"][:10], r["agency_name"], r["pin"], r["vendor_name"],
                    r["selection_method_description"], r["contract_amount"], r["short_title"]])

bar_scale = 400 / max(pair_total, cap_in_force)
cap_x = 200 + cap_in_force * bar_scale
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="700" height="170" font-family="sans-serif" font-size="12">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<text x="10" y="20" font-size="14" font-weight="bold">Law Department no-bid awards to one company, 2024-09-26</text>']
x = 200
colors = ["#3b6ea5", "#7fa7d1"]
for i, r in enumerate(sorted(pair, key=lambda r: r["request_id"])):
    width = float(r["contract_amount"]) * bar_scale
    svg.append(f'<rect x="{x:.1f}" y="50" width="{width:.1f}" height="36" fill="{colors[i % 2]}"/>')
    svg.append(f'<text x="{x + 4:.1f}" y="105">{r["pin"]}</text>')
    svg.append(f'<text x="{x + 4:.1f}" y="122">${float(r["contract_amount"]):,.2f}</text>')
    x += width
svg.append('<text x="10" y="73">Two awards, same day</text>')
svg.append(f'<text x="{x + 6:.1f}" y="73">${pair_total / 1e6:.2f}M</text>')
svg.append(f'<line x1="{cap_x:.1f}" y1="35" x2="{cap_x:.1f}" y2="140" stroke="#c0392b" stroke-dasharray="4"/>')
svg.append(f'<text x="{cap_x - 70:.1f}" y="158" fill="#c0392b">no-bid limit ${cap_in_force / 1e6:.1f}M per award</text>')
svg.append('</svg>')
(out / "chart.svg").write_text("\n".join(svg))

result = {
    "claimedState": "supported" if supported else "ruled_out",
    "agency": AGENCY,
    "awardDate": AWARD_DATE,
    "awards": [{"requestId": r["request_id"], "pin": r["pin"], "vendor": r["vendor_name"],
                "amountUsd": float(r["contract_amount"]), "title": r["short_title"],
                "notice": re.sub(r"<[^>]+>", "", r.get("additional_description_1", "")).replace("\xa0", " ").strip()}
               for r in sorted(pair, key=lambda r: r["request_id"])],
    "totalUsd": pair_total,
    "noBidCapInForceUsd": cap_in_force,
    "amountOverCapUsd": pair_total - cap_in_force,
    "firstNoBidAwardOver1mDate": first_over_1m,
    "consecutiveRequestIds": consecutive_ids,
    "bothForOperationsDivision": same_division,
    "priorLawDepartmentAwardsToVendor": len(prior_law_process_awards),
    "lawDepartmentNoBidAwardsListed": len(law_nobid),
    "nonDotSameDaySameVendorGroupsOverCap": non_dot_groups,
    "noBidYearlyMax": yearly_max,
}
(out / "result.json").write_text(json.dumps(result, indent=2))
print(json.dumps({k: result[k] for k in ("claimedState", "totalUsd", "noBidCapInForceUsd", "consecutiveRequestIds")}))
