import csv
import json
from collections import defaultdict
from pathlib import Path

NO_BID_METHOD = "M/WBE Noncompetitive Small Purchase"
SPLIT_DATE = "2025-12-17"

manifest = json.loads(Path("/inputs/manifest.json").read_text())


def load(marker):
    for item in manifest:
        if marker in item["canonicalId"]:
            return json.loads(Path(item["path"]).read_text())
    raise SystemExit(f"missing input: {marker}")


awards = load("GENERAL%20CONSTRUCTION")
yearly_max = load("max(contract_amount)")
first_over_1m = load("first_award_over_1m")[0]["first_award_over_1m"][:10]

cap_now = max(float(r["max_amount"]) for r in yearly_max)
split = [a for a in awards if a["start_date"].startswith(SPLIT_DATE) and a["selection_method_description"] == NO_BID_METHOD]
earlier = [a for a in awards if a["start_date"][:10] < SPLIT_DATE]

per_vendor = defaultdict(float)
for a in split:
    per_vendor[a["vendor_name"].rstrip(".").replace(",", "")] += float(a["contract_amount"])

all_at_cap = len(split) >= 2 and all(float(a["contract_amount"]) == cap_now for a in split)
vendor_over_cap = {v: t for v, t in per_vendor.items() if t > cap_now}
supported = all_at_cap and bool(vendor_over_cap)

out = Path("/out")
with (out / "transactions.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["request_id", "date", "agency", "pin", "vendor", "method", "amount_usd", "title"])
    for a in awards:
        w.writerow([a["request_id"], a["start_date"][:10], a["agency_name"], a["pin"], a["vendor_name"],
                    a["selection_method_description"], a["contract_amount"], a["short_title"]])

bars = [(a["start_date"][:10] + " " + a["short_title"][-22:], float(a["contract_amount"])) for a in awards]
height = 60 + 40 * len(bars)
scale = 420 / max(cap_now, max(v for _, v in bars))
cap_x = 230 + cap_now * scale
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" font-family="sans-serif" font-size="12">',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<text x="10" y="20" font-size="14" font-weight="bold">DOT on-call general construction awards (no-bid M/WBE route)</text>']
for i, (label, value) in enumerate(bars):
    y = 40 + 40 * i
    svg.append(f'<text x="10" y="{y + 16}">{label}</text>')
    svg.append(f'<rect x="230" y="{y}" width="{value * scale:.1f}" height="24" fill="#3b6ea5"/>')
    svg.append(f'<text x="{235 + value * scale:.1f}" y="{y + 16}">${value / 1e6:.2f}M</text>')
svg.append(f'<line x1="{cap_x:.1f}" y1="30" x2="{cap_x:.1f}" y2="{height - 10}" stroke="#c0392b" stroke-dasharray="4"/>')
svg.append(f'<text x="{cap_x - 120:.1f}" y="{height - 2}" fill="#c0392b">no-bid limit ${cap_now / 1e6:.1f}M</text>')
svg.append('</svg>')
(out / "chart.svg").write_text("\n".join(svg))

result = {
    "claimedState": "supported" if supported else "ruled_out",
    "agency": "Transportation",
    "splitDate": SPLIT_DATE,
    "splitAwards": [{"requestId": a["request_id"], "pin": a["pin"], "vendor": a["vendor_name"],
                     "amountUsd": float(a["contract_amount"]), "title": a["short_title"]} for a in split],
    "splitTotalUsd": sum(float(a["contract_amount"]) for a in split),
    "perVendorTotalUsd": dict(per_vendor),
    "observedNoBidCapUsd": cap_now,
    "firstNoBidAwardOver1mDate": first_over_1m,
    "allSplitAwardsExactlyAtCap": all_at_cap,
    "earlierAwards": [{"requestId": a["request_id"], "date": a["start_date"][:10], "pin": a["pin"],
                       "amountUsd": float(a["contract_amount"]), "title": a["short_title"]} for a in earlier],
    "noBidYearlyMax": yearly_max,
}
(out / "result.json").write_text(json.dumps(result, indent=2))
print(json.dumps({k: result[k] for k in ("claimedState", "splitTotalUsd", "perVendorTotalUsd", "observedNoBidCapUsd")}))
