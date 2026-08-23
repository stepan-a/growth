#!/usr/bin/env python3
"""Distribution internationale du PIB par tête (Penn World Table).

Estime par noyau la densité du logarithme du PIB par tête pour trois années
et produit ``data/rgdpc-density-{1960,2000,2023}.dat``. L'échantillon de pays
est celui, équilibré, des nations observées sur toute la période.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, kde, pwt
from growth.writers import write_dat

FIRST, LAST = 1960, 2023

#: Années représentées sur la figure ``tikz/density-1960-2000-2023.tex``.
SNAPSHOTS = (1960, 2000, 2023)

#: Nombre de points de la grille (doit être une puissance de deux).
GRID = 2 ** 9


def main(preview=False):
    table = pwt.load()
    years = list(range(FIRST, LAST + 1))
    block, countries = pwt.sample(table, ('rgdpo', 'pop'), years)
    logged = np.log(block['rgdpo'] / block['pop'])

    curves = {}
    for year in SNAPSHOTS:
        sample = logged[years.index(year), :]
        abscissa, f = kde.density(sample, GRID, kde.bandwidth(sample))
        write_dat(DATA / ('rgdpc-density-%d.dat' % year), abscissa, f)
        curves[year] = (abscissa, f)

    print('Densités estimées sur %d pays observés de %d à %d.'
          % (len(countries), FIRST, LAST))

    if preview:
        import matplotlib.pyplot as plt
        for year, (abscissa, f) in curves.items():
            plt.plot(abscissa, f, label=str(year))
        plt.legend()
        plt.show()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true',
                        help='affiche les densités estimées')
    main(**vars(parser.parse_args()))
