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

from datetime import date, timedelta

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
    m = (date(START, 1, 1) + timedelta(days=w["day"] - 1)).month - 1
    r = stream(w, "clima", w["day"])
    k = kind(w["day"])
    return dict(
        rain=round(base["rain"] * RAIN[k], 2),
        et=draw(r, ET0[m]),
        temp=draw(r, TEMP[m]),
        rad=draw(r, RAD[m]),
        year=k,
    )
