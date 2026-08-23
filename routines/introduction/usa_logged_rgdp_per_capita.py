#!/usr/bin/env python3
"""Séries historiques du PIB par tête aux États-Unis (base Maddison).

Produit ``data/usa_logged_rgdp_per_capita1.dat`` (à partir de 1800) et
``data/usa_logged_rgdp_per_capita2.dat`` (à partir de 1870, après la guerre
de Sécession).
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, maddison
from growth.writers import write_dat

SAMPLES = ((1800, 'usa_logged_rgdp_per_capita1.dat'),
           (1870, 'usa_logged_rgdp_per_capita2.dat'))


def main(statistics=False):
    table = maddison.load()
    for first, name in SAMPLES:
        years, gdppc = maddison.series(table, 'USA', 'gdppc', first)
        write_dat(DATA / name, years, np.log(gdppc))
        if statistics:
            factor = gdppc[-1] / gdppc[0]
            rate = (factor ** (1.0 / (years[-1] - years[0])) - 1.0) * 100.0
            print('États-Unis %d-%d : %.0f$ → %.0f$, facteur %.4g, '
                  'croissance annuelle moyenne %.4g%%'
                  % (years[0], years[-1], gdppc[0], gdppc[-1], factor, rate))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche les niveaux extrêmes et le taux de croissance moyen')
    main(**vars(parser.parse_args()))
