#!/usr/bin/env python3
"""Date à laquelle la consommation par tête retrouve son niveau initial.

Produit ``td/2/fig4.tikz``.
"""

import numpy as np
from solow import AXIS, DASHED, DASHED_RED, THICK, write

from growth import pgfplots as pgf

POINTS = 100
HORIZON = 5.0
CEILING = 1.3

INITIAL, GOLDEN = .7, 1.0


def main():
    t = np.linspace(0.0, HORIZON, POINTS)
    c = np.exp(-.25 / (t + .1))

    # Date de franchissement du niveau initial, prise sur la grille.
    crossing = t[np.argmin(np.abs(c - INITIAL))]

    content = '\n'.join([
        pgf.curve(t, c, THICK, label='$c(t)$'),
        pgf.segment([0.0, HORIZON], [INITIAL, INITIAL], DASHED),
        pgf.segment([0.0, HORIZON], [GOLDEN, GOLDEN], DASHED),
        pgf.segment([crossing, crossing], [0.0, CEILING], DASHED_RED),
        pgf.node(-1.0, INITIAL, '$c(0)$'),
        pgf.node(0.0, INITIAL, '$\\bullet$', anchor=None),
        pgf.node(-1.0, GOLDEN, '$c^{\\star}_{\\mathrm{or}}$'),
        pgf.node(crossing, -0.1, '$T$', anchor=None),
        pgf.node(0.0, -0.1, '$0$', anchor=None),
        pgf.node(HORIZON, 0.0, '$t$'),
    ])

    write('fig4.tikz',
          pgf.header('td/2/py/fig4.py')
          + pgf.axis(AXIS + ['xmin=0, xmax=5', 'ymin=0, ymax=1.3', 'axis lines=left'],
                     content))


if __name__ == '__main__':
    main()
