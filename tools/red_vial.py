#!/usr/bin/env python3
"""Dibuja la clase de vía de cada celda de Paths.java (fila AX11) para revisión del modelador.

Uso: python tools/red_vial.py [half] > docs/red_vial_propuesta.svg
Replica Paths.classify; si cambia allí, cambia aquí.
"""
import math
import sys

N, C = 249, 124
COLORS = {1: "#2b2b2b", 2: "#8a6a3b", 3: "#c9a86a", 4: "#dfe9d3", 5: "#3f8fb5", 6: "#7fc4d9"}
NAMES = {1: "Vía principal", 2: "Vía terciaria o carreteable", 3: "Trocha", 4: "Sendero o interior de parcela", 5: "Río", 6: "Vado"}


def road(x, y):
    a, b = abs(x), abs(y)
    if max(a, b) > 28:
        return min(abs(math.remainder(a, 5.6)), abs(math.remainder(b, 5.6))) < 0.45
    return (a < 0.6 or abs(a - 22) < 0.6 or abs(a - 9.5) < 0.45 or b < 0.5 or abs(b - 6.5) < 0.5
            or abs(b - 3.5) < 0.5 or abs(b - 14.5) < 0.5 or abs(b - 17.5) < 0.5 or abs(b - 20.5) < 0.5)


def classify(x, y, half):
    a, b = abs(x), abs(y)
    r = road(x, y)
    if half > 0 and abs(y - (-half + 3.1 + 0.55 * math.cos(x * 0.31) + 0.36 * math.sin(x * 0.72))) < 1.0:
        return 6 if r and max(a, b) > 28 else 5
    if not r:
        return 4
    if max(a, b) <= 28:
        return 1 if abs(b - 14.5) < 0.5 or abs(y - 6.5) < 0.5 or a < 0.6 else 2
    return 2 if a < 0.45 or b < 0.45 else 3


def main():
    half = float(sys.argv[1]) if len(sys.argv) > 1 else 62
    cells = []
    for j in range(N):
        for i in range(N):
            x, y = (i - C) * 0.5, (j - C) * 0.5
            if abs(x) > 57 or abs(y) > 57:
                continue
            k = classify(x, y, half)
            if k != 4:
                cells.append(f'<rect x="{x - .25:.2f}" y="{-y - .25:.2f}" width=".5" height=".5" fill="{COLORS[k]}"/>')
    legend = "".join(
        f'<rect x="-57" y="{60 + 4 * n}" width="3" height="3" fill="{COLORS[k]}" stroke="#555" stroke-width=".1"/>'
        f'<text x="-52.5" y="{62.6 + 4 * n}" font-size="2.6" font-family="sans-serif">{NAMES[k]}</text>'
        for n, k in enumerate(sorted(NAMES))
    )
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -62 120 148" width="720" height="888">'
          f'<rect x="-57" y="-57" width="114" height="114" fill="{COLORS[4]}"/>'
          f'<rect x="-28" y="-28" width="56" height="56" fill="none" stroke="#999" stroke-width=".2" stroke-dasharray="1 1"/>'
          f'{"".join(cells)}'
          f'<text x="0" y="-59" font-size="3" text-anchor="middle" font-family="sans-serif">Propuesta de clases de vía (Paths.java · AX11) · semilado {half:g}</text>'
          f'{legend}</svg>')


if __name__ == "__main__":
    main()
