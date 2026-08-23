#!/usr/bin/env python3
"""Transition monotone de la consommation par tête vers l'état stationnaire.

Produit ``td/2/fig3.tikz``.
"""

import numpy as np
from solow import AXIS, DASHED, THICK, write

from growth import pgfplots as pgf

POINTS = 100
HORIZON = 5.0

#: Niveaux initial et de règle d'or figurés par les horizontales.
INITIAL, GOLDEN = .5, 1.2


def main():
    t = np.linspace(0.0, HORIZON, POINTS)
    c = np.exp(-.25 * t) + 1.0

    content = '\n'.join([
        pgf.curve(t, c, THICK, label='$c(t)$'),
        pgf.segment([0.0, HORIZON], [INITIAL, INITIAL], DASHED),
        pgf.segment([0.0, HORIZON], [GOLDEN, GOLDEN], DASHED),
        pgf.node(-1.0, INITIAL, '$c(0)$'),
        pgf.node(-1.0, GOLDEN, '$c^{\\star}_{\\mathrm{or}}$'),
        pgf.node(HORIZON, 0.0, '$t$'),
        pgf.node(0.0, INITIAL, '$\\bullet$', anchor=None),
    ])

    write('fig3.tikz',
          pgf.header('td/2/py/fig3.py')
          + pgf.axis(AXIS + ['xmin=0, xmax=5', 'ymin=0, ymax=2.5', 'axis lines=left'],
                     content))


if __name__ == '__main__':
    main()
