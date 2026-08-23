#!/usr/bin/env python3
"""Consommation par tête à l'état stationnaire en fonction du taux d'épargne.

Produit ``td/2/fig2.tikz`` et situe la règle d'or ($s=\\alpha$).
"""

import numpy as np
from solow import ALPHA, AXIS, DASHED, THICK, N, DELTA, write

from growth import pgfplots as pgf

POINTS = 200


def main():
    s = np.linspace(0.0, 1.0, POINTS)
    k = (s / (N + DELTA)) ** (1.0 / (1.0 - ALPHA))
    c = (1.0 - s) * k ** ALPHA

    content = '\n'.join([
        pgf.curve(s, c, THICK),
        pgf.segment([ALPHA, ALPHA], [0.0, c.max()], DASHED),
        pgf.node(ALPHA, -0.1, '$s_{\\mathrm{or}}=\\alpha$'),
        pgf.node(0.0, -0.1, '$0$', anchor=None),
        pgf.node(1.0, -0.1, '$1$', anchor=None),
        pgf.node(1.12, 0.0, '$s$'),
        pgf.node(0.0, 2.05, '$c^{\\star}(s)$', anchor='left'),
    ])

    write('fig2.tikz',
          pgf.header('td/2/py/fig2.py')
          + pgf.axis(AXIS + ['xmin=0, xmax=1.1', 'ymin=0, ymax=2', 'axis lines=left'],
                     content))


if __name__ == '__main__':
    main()
