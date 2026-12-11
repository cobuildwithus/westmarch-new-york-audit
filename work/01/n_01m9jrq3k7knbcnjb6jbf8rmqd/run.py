import csv
import json
from collections import defaultdict
from pathlib import Path

NO_BID_METHOD = "M/WBE Noncompetitive Small Purchase"
TOWING_DATE = "2026-08-05"

manifest = json.loads(Path("/inputs/manifest.json").read_text())


def load(marker):
    for item in manifest:
        if marker in item["canonicalId"]:
            return json.loads(Path(item["path"]).read_text())
    raise SystemExit(f"missing input: {marker}")


def vendor_key(name):
    return name.upper().rstrip(".").replace(",", "").strip()


dot_no_bid = load("RESTAURANT")
monthly_max = load("date_trunc_ym")
towing_history = load("BREEN")

cap_by_month = {m["month"][:7]: float(m["max_amount"]) for m in monthly_max}
cap_now = max(cap_by_month.values())
cap_start = min(month for month, value in cap_by_month.items() if value == cap_now)


def limit_on(date):
    return cap_now if date[:7] >= cap_start else cap_by_month[date[:7]]


same_day_groups = defaultdict(list)
for a in dot_no_bid:
    same_day_groups[(a["start_date"][:10], vendor_key(a["vendor_name"]))].append(a)

pairs = []
for (date, vendor), awards in sorted(same_day_groups.items()):
    if len(awards) < 2:
        continue
    total = sum(float(a["contract_amount"]) for a in awards)
    pairs.append({
        "date": date,
        "vendor": awards[0]["vendor_name"],
        "awards": [{"requestId": a["request_id"], "pin": a["pin"], "amountUsd": float(a["contract_amount"]),
                    "title": a["short_title"]} for a in awards],
        "totalUsd": total,
        "noBidLimitThatMonthUsd": limit_on(date),
        "totalOverLimit": total > limit_on(date),
        "eachExactlyAtLimit": all(float(a["contract_amount"]) == limit_on(date) for a in awards),
    })

towing = next((p for p in pairs if p["date"] == TOWING_DATE), None)
supported = bool(towing and towing["eachExactlyAtLimit"] and towing["totalOverLimit"])

earlier_dot_towing = [r for r in towing_history
                      if r["agency_name"] == "Transportation" and "TUG" not in r["short_title"].upper()
                      and r["start_date"][:10] < TOWING_DATE]
breen_other = [r for r in towing_history if "BREEN" in r["vendor_name"].upper() and r["agency_name"] != "Transportation"]

out = Path("/out")
with (out / "transactions.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["request_id", "date", "agency", "pin", "vendor", "method", "amount_usd", "title"])
    for r in {r["request_id"]: r for r in towing_history + dot_no_bid}.values():
        w.writerow([r["request_id"], r["start_date"][:10], r["agency_name"], r["pin"], r["vendor_name"],
                    r["selection_method_description"], r["contract_amount"], r["short_title"]])

rows = [(p["date"] + " " + p["vendor"][:22], a["amountUsd"], p["noBidLimitThatMonthUsd"], a["title"][:34])
        for p in pairs for a in p["awards"]]
height = 70 + 34 * len(rows)
scale = 360 / cap_now
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{height}" font-family="sans-serif" font-size="11">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<text x="10" y="20" font-size="14" font-weight="bold">NYC DOT same-day no-bid awards to the same company</text>',
       '<text x="10" y="38" fill="#c0392b">red line = no-bid limit on that date</text>']
for i, (label, value, cap, title) in enumerate(rows):
    y = 50 + 34 * i
    svg.append(f'<text x="10" y="{y + 11}">{label}</text>')
    svg.append(f'<text x="10" y="{y + 24}" fill="#666">{title}</text>')
    svg.append(f'<rect x="250" y="{y}" width="{value * scale:.1f}" height="22" fill="#3b6ea5"/>')
    svg.append(f'<line x1="{250 + cap * scale:.1f}" y1="{y - 3}" x2="{250 + cap * scale:.1f}" y2="{y + 25}" stroke="#c0392b" stroke-width="2"/>')
    svg.append(f'<text x="{255 + max(value, cap) * scale:.1f}" y="{y + 15}">${value / 1e6:.2f}M</text>')
svg.append('</svg>')
(out / "chart.svg").write_text("\n".join(svg))

result = {
    "claimedState": "supported" if supported else "ruled_out",
    "agency": "Transportation",
    "headlinePair": towing,
    "allSameDaySameVendorPairs": pairs,
    "observedNoBidLimitUsd": cap_now,
    "limitFirstSeenMonth": cap_start,
    "earlierDotNonTugTowingAwards": [{"requestId": r["request_id"], "date": r["start_date"][:10], "pin": r["pin"],
                                      "vendor": r["vendor_name"], "amountUsd": float(r["contract_amount"])}
                                     for r in earlier_dot_towing],
    "sameVendorOtherAgencyAwards": [{"date": r["start_date"][:10], "agency": r["agency_name"], "pin": r["pin"],
                                     "method": r["selection_method_description"],
                                     "amountUsd": float(r["contract_amount"]), "title": r["short_title"]}
                                    for r in breen_other],
}
(out / "result.json").write_text(json.dumps(result, indent=2))
print(json.dumps({"claimedState": result["claimedState"], "headlineTotalUsd": towing and towing["totalUsd"],
                  "limitUsd": cap_now, "pairs": len(pairs)}))
