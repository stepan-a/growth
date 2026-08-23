#!/usr/bin/env python3
"""Ratio capital sur production en France (Penn World Table).

Produit ``data/fra_k_over_y_ratio.dat``.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import DATA, pwt
from growth.writers import write_dat

YEARS = range(1950, 2024)


def main(statistics=False):
    table = pwt.load()
    block, countries = pwt.sample(table, ('rgdpna', 'rnna'), YEARS)
    ratio = block['rnna'] / block['rgdpna']

    france = countries.index('FRA')
    years = list(YEARS)
    write_dat(DATA / 'fra_k_over_y_ratio.dat', years, ratio[:, france])

    if statistics:
        print('France %d-%d : ratio K/Y moyen %.4g (de %.4g à %.4g)'
              % (years[0], years[-1], ratio[:, france].mean(),
                 ratio[0, france], ratio[-1, france]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche quelques statistiques descriptives')
    main(**vars(parser.parse_args()))
