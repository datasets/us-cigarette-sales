"""Download the CDC's Tax Burden on Tobacco table, state populations and the consumer price index.
    python3 scripts/fetch.py        (standard library only)

This dataset is a frozen snapshot: the CDC's table stops at 2019. The script records how archive/ was made.
Writes archive/tax-burden-on-tobacco.csv, archive/population.csv, archive/cpi-november.csv and archive/sources.json.
archive/published-national.csv was copied by hand (see its source column).
"""
import csv, datetime, hashlib, io, json, pathlib, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
CDC = "https://data.cdc.gov/resource/7nwe-3aj9.csv?$limit=50000&$order=locationabbr,year,submeasureid"
BEA = "https://apps.bea.gov/regional/zip/SAINC.zip"
CPI = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS&cosd=1970-01-01&coed=2019-12-31"
YEARS = range(1970, 2020)


def get(url):
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 4:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(8 * attempt)


def save(name, head, rows):
    with open(ARCHIVE / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


files = []


def note(name, url, body, what):
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "kept": what})


ARCHIVE.mkdir(exist_ok=True)
body = get(CDC)
(ARCHIVE / "tax-burden-on-tobacco.csv").write_bytes(body)
states = {r["locationdesc"] for r in csv.DictReader(io.StringIO(body.decode()))}
note("tax-burden-on-tobacco.csv", CDC, body, "as served")

body = get(BEA)
text = zipfile.ZipFile(io.BytesIO(body)).read("SAINC1__ALL_AREAS_1929_2025.csv").decode("latin-1")
rows = [(r["GeoName"].strip(" *"), y, int(r[str(y)])) for r in csv.DictReader(io.StringIO(text))
        if r["LineCode"] == "2" and r["GeoName"].strip(" *") in states | {"United States"} for y in YEARS]
save("population.csv", ["state", "year", "population"], rows)
note("population.csv", BEA, body, "table SAINC1, line 2 (population), states and United States, 1970-2019")

body = get(CPI)
save("cpi-november.csv", ["year", "cpi_u"], [(r["observation_date"][:4], r["CPIAUCNS"]) for r in csv.DictReader(io.StringIO(body.decode()))
                                            if r["observation_date"][5:7] == "11"])
note("cpi-november.csv", CPI, body, "November of each year")
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2) + "\n")
print(len(states), "places,", len(rows), "population rows")
