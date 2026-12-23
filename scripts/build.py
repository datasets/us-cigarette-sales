"""Build data/us-cigarette-sales.csv from archive/.
    python3 scripts/build.py        (standard library only)

One row per state and year, plus a United States row worked out from the states:
packs per person is weighted by population; prices and taxes are weighted by packs sold.
"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
YEARS = range(1970, 2020)
COLUMNS = {
    "Cigarette Consumption (Pack Sales Per Capita)": "packs",
    "Average Cost per pack": "price",
    "State Tax per pack": "state_tax",
    "Federal and State Tax per pack": "tax",
    "Federal and State tax as a Percentage of Retail Price": "share",
    "Gross Cigarette Tax Revenue": "revenue",
}
# Federal tax per 1,000 small cigarettes on 1 November, from the first year each rate applied.
# To 2008: TTB, https://www.ttb.gov/tax-audit/historical-tax-rates. From 1 April 2009: 26 U.S.C. 5701(b), $50.33.
FEDERAL = {1970: 4.00, 1983: 8.00, 1991: 10.00, 1993: 12.00, 2000: 17.00, 2002: 19.50, 2009: 50.33}
MISPRINTS = {("AL", 1982), ("WA", 1982), ("WA", 1984), ("MN", 1989), ("MA", 1993)}


def stop(msg):
    raise SystemExit("build: " + msg)


def read(name):
    return list(csv.DictReader(open(ROOT / "archive" / name)))


v, names = {}, {}
for r in read("tax-burden-on-tobacco.csv"):
    if r["submeasuredesc"] not in COLUMNS:
        stop(f"new measure {r['submeasuredesc']}")
    k = (r["locationabbr"], int(r["year"]), COLUMNS[r["submeasuredesc"]])
    if k in v:
        stop(f"repeated {k}")
    v[k] = float(r["data_value"])
    names[r["locationabbr"]] = r["locationdesc"]
want = {(s, y, c) for s in names for y in YEARS for c in COLUMNS.values()}
if len(names) != 51 or set(v) != want:
    stop(f"{len(names)} places; keys differ: {sorted(want ^ set(v))[:5]}")

pop = {(r["state"], int(r["year"])): int(r["population"]) for r in read("population.csv")}
cpi = {int(r["year"]): float(r["cpi_u"]) for r in read("cpi-november.csv")}
if set(cpi) != set(YEARS):
    stop("price index has gaps")


def federal(y):
    return FEDERAL[max(k for k in FEDERAL if k <= y)] * 20 / 1000


rows, us = [], {}
for y in YEARS:
    P = {s: pop[names[s], y] for s in names}
    total = pop["United States", y]
    if sum(P.values()) != total:
        stop(f"{y}: state populations do not add up")
    packs = {s: v[s, y, "packs"] * P[s] for s in names}
    allp = sum(packs.values())
    wt = lambda c: sum(packs[s] * v[s, y, c] for s in names) / allp  # noqa: E731
    u = us[y] = dict(packs=allp / total, price=wt("price"), state_tax=wt("state_tax"), tax=wt("tax"), revenue=sum(v[s, y, "revenue"] for s in names))
    u["share"] = 100 * u["tax"] / u["price"]
    rows.append(("United States", "US", y, u, total))
    for s in names:
        d = {c: v[s, y, c] for c in COLUMNS.values()}
        if not (5 < d["packs"] < 300 and 0.2 < d["price"] < 12 and 0 < d["state_tax"] < d["price"] and d["tax"] < d["price"]):
            stop(f"{s} {y} out of range: {d}")
        # The CDC's printed share has misprints (Massachusetts 1993 is 89.3, should be 39.3), so it is worked out again here.
        share = 100 * d["tax"] / d["price"]
        if abs(share - d["share"]) > 1.35 and (s, y) not in MISPRINTS:
            stop(f"{s} {y}: tax share does not match tax and price")
        d["share"] = share
        rows.append((names[s], s, y, d, P[s]))

# The United States row must match the national figures the book itself prints, where we have them.
for r in read("published-national.csv"):
    y, got, pub = int(r["year"]), us[int(r["year"])][r["measure"]], float(r["value"])
    tol = 1 if r["measure"] == "packs" else 0.01
    if abs(got - pub) > tol and not (r["measure"] == "packs" and y < 1983):  # before 1983 the printed series is higher; see README
        stop(f"{y} {r['measure']}: worked out {got:.3f}, printed {pub}")

rows.sort(key=lambda r: (r[1] != "US", r[0], r[2]))
with open(ROOT / "data" / "us-cigarette-sales.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["state", "state_code", "year", "packs_per_person", "price_usd", "price_2019_usd", "state_tax_usd", "federal_tax_usd",
                "federal_and_state_tax_usd", "tax_share_of_price_pct", "state_tax_revenue_usd", "population"])
    for name, code, y, d, p in rows:
        w.writerow([name, code, y, f"{d['packs']:.1f}", f"{d['price']:.3f}", f"{d['price'] * cpi[2019] / cpi[y]:.2f}", f"{d['state_tax']:.4f}".rstrip("0").rstrip("."),
                    f"{federal(y):.4f}".rstrip("0").rstrip("."), f"{d['tax']:.4f}".rstrip("0").rstrip("."), f"{d['share']:.1f}", round(d["revenue"]), p])
print("us-cigarette-sales.csv", len(rows))
