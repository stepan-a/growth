#!/usr/bin/env python3
"""Série historique du PIB par tête au Royaume-Uni (base Maddison).

Produit ``data/gbr_logged_rgdp_per_capita.dat`` à partir de 1700, première
année observée annuellement.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, maddison
from growth.writers import write_dat

FIRST = 1700


def main(statistics=False):
    table = maddison.load()
    years, gdppc = maddison.series(table, 'GBR', 'gdppc', FIRST)
    write_dat(DATA / 'gbr_logged_rgdp_per_capita.dat', years, np.log(gdppc))
    if statistics:
        factor = gdppc[-1] / gdppc[0]
        rate = (factor ** (1.0 / (years[-1] - years[0])) - 1.0) * 100.0
        print('Royaume-Uni %d-%d : facteur %.4g, croissance annuelle moyenne %.4g%%'
              % (years[0], years[-1], factor, rate))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche le facteur multiplicatif et le taux de croissance moyen')
    main(**vars(parser.parse_args()))
