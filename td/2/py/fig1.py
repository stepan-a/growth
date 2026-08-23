#!/usr/bin/env python3
"""Diagramme de Solow : effet d'une hausse permanente du taux d'épargne.

Produit ``td/2/fig1.tikz``.
"""

import numpy as np
from solow import ALPHA, AXIS, BLACK, DASHED, MARKS, THICK, THICK_RED, N, DELTA, write

from growth import pgfplots as pgf

#: Taux d'épargne avant et après le choc.
LOW, HIGH = .15, .30

#: Nombre de points de la grille de capital par tête.
POINTS = 500


def main():
    # États stationnaires associés aux deux taux d'épargne.
    k_low = (LOW / (N + DELTA)) ** (1.0 / (1.0 - ALPHA))
    k_high = (HIGH / (N + DELTA)) ** (1.0 / (1.0 - ALPHA))

    kmax = 4.0 * k_low
    k = np.linspace(0.0, kmax, POINTS)

    # Trajectoire de transition, figurée par une file de triangles.
    steps = np.arange(1.0, np.floor(k_high - k_low - 1.0) + 1.0)
    arrows = k_low + steps

    content = '\n'.join([
        pgf.segment([0.0, kmax], [0.0, (N + DELTA) * kmax], BLACK),
        pgf.curve(k, LOW * k ** ALPHA, THICK),
        pgf.curve(k, HIGH * k ** ALPHA, THICK_RED),
        pgf.segment([k_low, k_low], [0.0, LOW * k_low ** ALPHA], DASHED),
        pgf.segment([k_high, k_high], [0.0, HIGH * k_high ** ALPHA], DASHED),
        pgf.curve(arrows, np.zeros_like(arrows), MARKS),
        pgf.node(k_low, -0.1, '$k(0)$'),
        pgf.node(k_high, -0.1, '$k^{\\star}$'),
        pgf.node(kmax + 0.1, LOW * kmax ** ALPHA, '$\\underline{s}k^{\\alpha}$'),
        pgf.node(kmax + 0.1, HIGH * kmax ** ALPHA, '$\\overline{s}k^{\\alpha}$'),
    ])

    write('fig1.tikz',
          pgf.header('td/2/py/fig1.py')
          + pgf.axis(AXIS + ['xmin=0, xmax=30', 'ymin=0, ymax=1.4', 'axis lines=left'],
                     content))


if __name__ == '__main__':
    main()
