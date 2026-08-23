#!/usr/bin/env python3
"""Démographie française depuis 1820 (base Maddison).

Produit ``data/fra_logged_population.dat`` (logarithme de la population),
``data/fra_population_growth.dat`` (taux de croissance annuel, en %) et
``tikz/fra-population-growth.tex``, dont la ligne horizontale rouge repère la
croissance moyenne sur la période — valeur engendrée plutôt qu'écrite à la
main, afin qu'elle suive les données.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, TIKZ, maddison
from growth.writers import write_dat, write_tikz

FIRST = 1820

TEMPLATE = """\\begin{tikzpicture}

  \\begin{axis}[/pgf/number format/1000 sep={},scale=1, enlargelimits=false, color=blue!30!black]
    \\addplot[style={black,mark=none}] table[x index=0, y index=1, col sep=space]{../data/fra_population_growth.dat};
    \\addplot[mark=none, red, domain=%(first)d:%(last)d] {%(mean).15g};
  \\end{axis}

\\end{tikzpicture}"""


def main(statistics=False):
    table = maddison.load()
    years, pop = maddison.series(table, 'FRA', 'pop', FIRST)
    pop = 1000.0 * pop

    write_dat(DATA / 'fra_logged_population.dat', years, np.log(pop))

    rates = 100.0 * np.diff(np.log(pop))
    write_dat(DATA / 'fra_population_growth.dat', years[1:], rates)

    write_tikz(TIKZ / 'fra-population-growth.tex',
               TEMPLATE % dict(first=years[1], last=years[-1], mean=rates.mean()))

    if statistics:
        print('France %d-%d : croissance démographique annuelle moyenne %.15g%%'
              % (years[1], years[-1], rates.mean()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche le taux de croissance démographique moyen')
    main(**vars(parser.parse_args()))
