"""uv run --with openpyxl python ops/series.py precios.xlsx normales.json"""

import sys, json, hashlib, statistics
from pathlib import Path
import openpyxl

prices, rain = map(Path, sys.argv[1:])
products = dict(
    corn="Maíz amarillo trillado",
    rice="Arroz de primera",
    beans="Fríjol Zaragoza",
    yam="Ñame espino",
    banana="Plátano hartón verde",
)
raw = {p: {} for p in products.values()}
for date, _, product, _, place, price, *rest in openpyxl.load_workbook(
    prices, read_only=True, data_only=True
)["2025"].values:
    if place == "Cartagena, Bazurto" and product in raw:
        assert date.month not in raw[product] and price > 0
        raw[product][date.month] = price
index = {
    k: [round(raw[p][m] / statistics.mean(raw[p].values()), 5) for m in range(1, 13)]
    for k, p in products.items()
}
months = "ene feb mar abr may jun jul ago sep oct nov dic".split()
series = {}
for row in json.loads(rain.read_text()):
    if row["periodo"] != "1991-2020" or row.get("c_digo") != "29035110":
        continue
    key = row["par_metro"]
    if key.startswith(("PRECIPITACIÓN", "No. DE DIAS")):
        series["mm" if key.startswith("P") else "days"] = [
            float(row[m]) for m in months
        ]
assert len(series) == 2
info = dict(
    station="San Pablo 29035110",
    normal=series,
    products=products,
    index=index,
    sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in (prices, rain)],
)
Path("campo/series.json").write_text(
    json.dumps(info, indent=2, ensure_ascii=False) + "\n"
)
