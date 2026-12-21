"""Clima de la tesis (opción `clima`).

Fuente: WellProdSim, datos de María La Baja (resources/data/mariaLaBaja/*.json) y la
secuencia de años secos, normales y húmedos de wpsConfig.properties (data.rainfall.AAAA).

- La lluvia diaria sigue la serie de la estación San Pablo que ya usa Matuya
  (evidence.climate), multiplicada por el tipo de año de la tesis: seco 0,95 y húmedo
  1,05. Es lo que traen los archivos rainfall-dry y rainfall-wet; los registros del
  IDEAM muestran anomalías de El Niño y La Niña mayores en el Caribe: parámetro incierto.
- La evapotranspiración de referencia (ET0), la temperatura y la radiación salen de la
  media y la desviación de cada mes, recortadas a su mínimo y máximo.
"""

import calendar
from datetime import date, timedelta
from math import acos, cos, pi, radians, sin, tan

from .evidence import climate as station, stream

# (media, desviación, mínimo, máximo) por mes, enero a diciembre.
ET0 = [(3.89, 0.103, 3.83, 4.01), (4.07, 0.17, 3.97, 4.27), (4.06, 0.14, 3.96, 4.23),
       (3.93, 0.13, 3.81, 4.08), (3.57, 0.08, 3.49, 3.66), (3.58, 0.14, 3.48, 3.75),
       (3.77, 0.14, 3.65, 3.93), (3.74, 0.13, 3.63, 3.89), (3.46, 0.12, 3.33, 3.57),
       (3.26, 0.08, 3.17, 3.34), (3.21, 0.07, 3.13, 3.28), (3.51, 0.07, 3.44, 3.59)]
TEMP = [(27.3, 0.507, 26.8, 27.81), (27.7, 0.384, 27.26, 27.95), (28, 0.45, 27.49, 28.34),
        (28.1, 0.36, 27.2, 28.41), (27.85, 0.16, 27.69, 28.02), (27.79, 0.19, 27.56, 27.9),
        (27.78, 0.32, 27.45, 28.11), (27.66, 0.31, 27.3, 27.89), (27.35, 0.39, 26.93, 27.71),
        (27.01, 0.29, 26.7, 27.3), (27.13, 0.35, 26.8, 27.49), (27.18, 0.54, 26.7, 27.77)]
RAD = [(7.89, 0.52, 7.32, 8.35), (7.21, 0.55, 6.64, 7.75), (6.07, 0.39, 5.68, 6.47),
       (5.4, 0.33, 5.1, 5.77), (4.62, 0.26, 4.47, 4.93), (4.97, 0.46, 4.68, 5.5),
       (5.62, 0.44, 5.32, 6.14), (5.3, 0.4, 5.06, 5.76), (4.4, 0.29, 4.19, 4.73),
       (4.39, 0.24, 4.21, 4.67), (5.07, 0.25, 4.87, 5.35), (6.77, 0.42, 6.33, 7.18)]
YEARS = {2022: "húmedo", 2023: "seco", 2024: "seco", 2025: "normal", 2026: "húmedo",
         2027: "seco", 2028: "normal", 2029: "normal", 2030: "húmedo", 2031: "húmedo",
         2032: "seco", 2033: "húmedo", 2034: "seco", 2035: "seco"}
RAIN = {"seco": 0.95, "normal": 1.0, "húmedo": 1.05}
START = 2025  # el día 1 de Matuya es el 1 de enero de 2025 (evidence.month)

# Lluvia generada (opción `lluviaTesis`, SMCS II-C): total mensual del año normal de la tesis
# (rainfall normal, mm), días húmedos con probabilidad proporcional al total del mes y montos
# exponenciales que conservan la media mensual.
RAIN_MONTH = [28.39, 30.07, 49.35, 132.29, 201.74, 193.41, 190.03, 121.97, 220.4, 251.9, 188.87, 94.28]
WET_MAX = 0.55  # probabilidad máxima de día húmedo (tesis, SMCS)
WET_MIN = 0.07  # probabilidad mínima (tesis, SMCS)

# Radiación de Ångström (opción `angstrom`, FAO-56 ec. 21–25 y 35): Rs = (a + b·n/N)·Ra con Ra y
# la duración astronómica del día N a la latitud de María La Baja. RAD trae las horas de sol n.
LATITUDE = 10.0  # grados norte (tesis, SMCS)
A_S = 0.25  # a_s de Ångström (tesis, ShortWaveRadiationLayer)
B_S = 0.50  # b_s (tesis)
GSC = 0.0820  # constante solar, MJ m⁻² min⁻¹ (FAO-56)


def extraterrestrial(doy, lat=LATITUDE):
    """Ra (MJ m⁻² d⁻¹) y N (h) para el día del año, FAO-56 ec. 21–25 y 34."""
    phi = radians(lat)
    dr = 1 + 0.033 * cos(2 * pi * doy / 365)
    delta = 0.409 * sin(2 * pi * doy / 365 - 1.39)
    ws = acos(max(-1.0, min(1.0, -tan(phi) * tan(delta))))
    ra = 24 * 60 / pi * GSC * dr * (ws * sin(phi) * sin(delta) + cos(phi) * cos(delta) * sin(ws))
    return ra, 24 / pi * ws


def solar(doy, n):
    """Radiación solar de onda corta Rs (MJ m⁻² d⁻¹) con n horas de sol."""
    ra, big_n = extraterrestrial(doy)
    return (A_S + B_S * min(1.0, n / big_n)) * ra


# Rs media anual con la n media de cada mes (día 15): referencia de los crecimientos relativos.
RS_MEAN = sum(solar(date(2025, m + 1, 15).timetuple().tm_yday, RAD[m][0]) for m in range(12)) / 12


def rain(w, m, k):
    """Un día de lluvia del generador de dos partes (mm)."""
    total = RAIN_MONTH[m] * RAIN[k]
    days = calendar.monthrange(year(w["day"]), m + 1)[1]
    p = min(WET_MAX, max(WET_MIN, WET_MAX * total / max(RAIN_MONTH)))
    r = stream(w, "lluvia", w["day"])
    if r.random() >= p:
        return 0.0
    return round(r.expovariate(1 / (total / (days * p))), 2)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("clima", False)


def year(day):
    return (date(START, 1, 1) + timedelta(days=day - 1)).year


def kind(day):
    """Tipo de año de la tesis. Después de 2035 la secuencia vuelve a empezar en 2022."""
    y = year(day)
    return YEARS[2022 + (y - 2022) % len(YEARS)]


def draw(r, row):
    mean, sd, low, high = row
    return round(min(high, max(low, r.gauss(mean, sd))), 2)


def weather(w):
    base = station(w)
    today = date(START, 1, 1) + timedelta(days=w["day"] - 1)
    m = today.month - 1
    r = stream(w, "clima", w["day"])
    k = kind(w["day"])
    flags = w.get("lab", {}).get("flags", {})
    n = draw(r, RAD[m])
    rs = round(solar(today.timetuple().tm_yday, n), 2)
    out = dict(
        rain=rain(w, m, k) if flags.get("lluviaTesis") else round(base["rain"] * RAIN[k], 2),
        et=draw(r, ET0[m]),
        temp=draw(r, TEMP[m]),
        rad=n,
        rs=rs,  # MJ m⁻² d⁻¹, para la biomasa absoluta de la tesis
        year=k,
    )
    if flags.get("angstrom"):
        # El crecimiento relativo usa Rs y su media en vez de las horas de sol.
        out.update(rad=rs, radMean=round(RS_MEAN, 3))
    return out
