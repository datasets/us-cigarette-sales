"""Print the figures quoted in README.md, datapackage.json and the chart titles, from data/.
    python3 scripts/facts.py
"""
import csv, pathlib

D = {}
for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent / "data" / "us-cigarette-sales.csv")):
    D.setdefault(r["state"], {})[int(r["year"])] = {k: float(x) for k, x in r.items() if k not in ("state", "state_code", "year")}
US = D.pop("United States")
K, last = "packs_per_person", 2019
for y in (1970, 1978, 1990, 2000, 2010, 2019):
    print("US", y, {k: US[y][k] for k in (K, "price_usd", "price_2019_usd", "state_tax_usd", "federal_and_state_tax_usd", "tax_share_of_price_pct")})
pk = max(US, key=lambda y: US[y][K])
print("peak", pk, US[pk][K], "| change to 2019 from peak %.1f%%, from 1970 %.1f%%" % (100 * (US[last][K] / US[pk][K] - 1), 100 * (US[last][K] / US[1970][K] - 1)))
print("years up since peak:", [y for y in US if y > pk and US[y][K] > US[y - 1][K]])
print("packs sold, billions:", {y: round(US[y][K] * US[y]["population"] / 1e9, 1) for y in (1970, pk, 1981, last)}, "highest year", max(US, key=lambda y: US[y][K] * US[y]["population"]))
print("price x since 1970: %.1f, in 2019 dollars %.2f" % (US[last]["price_usd"] / US[1970]["price_usd"], US[last]["price_2019_usd"] / US[1970]["price_2019_usd"]))
for c in ("price_2019_usd", "tax_share_of_price_pct"):
    print(c, "lowest:", min((US[y][c], y) for y in US), "highest:", max((US[y][c], y) for y in US))
for c in (K, "price_usd", "state_tax_usd", "tax_share_of_price_pct"):
    s = sorted(((v[last][c], n) for n, v in D.items()), reverse=True)
    print(c, last, "top", s[:5], "bottom", s[-5:])
s = sorted((round(100 * (v[last][K] / v[1970][K] - 1), 1), n) for n, v in D.items())
print("change since 1970:", s[:5], "...", s[-5:], "| fell in", sum(x < 0 for x, _ in s), "of", len(s))
top = {y: max(D, key=lambda n: D[n][y][K]) for y in US}
print("top place by year:", {n: [y for y in top if top[y] == n] for n in sorted(set(top.values()))})
print("places above US 2019:", sum(v[last][K] > US[last][K] for v in D.values()))
for n in ("New Hampshire", "New York", "Massachusetts", "Vermont", "Maine", "Kentucky", "California", "District of Columbia"):
    print(n, {y: D[n][y][K] for y in (1970, 1990, 2000, last)}, "2019 price", D[n][last]["price_usd"], "state tax", D[n][last]["state_tax_usd"])
