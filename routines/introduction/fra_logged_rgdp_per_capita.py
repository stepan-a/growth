#!/usr/bin/env python3
"""Séries historiques du PIB par tête en France (base Maddison).

Produit ``data/fra_logged_rgdp_per_capita1.dat`` (échantillon complet, à
partir de 1280 — première année observée annuellement) et
``data/fra_logged_rgdp_per_capita2.dat`` (à partir de 1820, seuil retenu par
les transparents pour isoler le décollage postérieur à la Révolution).
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, maddison
from growth.writers import write_dat

#: Premières années des deux échantillons.
SAMPLES = ((1280, 'fra_logged_rgdp_per_capita1.dat'),
           (1820, 'fra_logged_rgdp_per_capita2.dat'))


def main(statistics=False):
    table = maddison.load()
    for first, name in SAMPLES:
        years, gdppc = maddison.series(table, 'FRA', 'gdppc', first)
        write_dat(DATA / name, years, np.log(gdppc))
        if statistics:
            factor = gdppc[-1] / gdppc[0]
            rate = (factor ** (1.0 / (years[-1] - years[0])) - 1.0) * 100.0
            print('France %d-%d : facteur %.4g, croissance annuelle moyenne %.4g%%'
                  % (years[0], years[-1], factor, rate))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche le facteur multiplicatif et le taux de croissance moyen')
    main(**vars(parser.parse_args()))
