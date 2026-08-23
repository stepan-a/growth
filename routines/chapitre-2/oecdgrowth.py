#!/usr/bin/env python3
"""Convergence des pays de l'OCDE (Penn World Table).

Produit ``tikz/oecd-1950-2023.tex`` : le nuage « croissance annuelle moyenne
contre logarithme du PIB par tête initial » restreint aux pays de l'OCDE, et
la droite de régression associée.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import TIKZ, pwt, scatter
from growth.writers import write_tikz

FIRST, LAST = 1950, 2023

#: Membres fondateurs et historiques de l'OCDE. La Grèce et la Corée du Sud
#: ne figurent pas sur la figure, faute d'être observées sur toute la période.
OECD = ('AUS', 'AUT', 'BEL', 'CAN', 'CHE', 'DEU', 'DNK', 'ESP', 'FIN', 'FRA',
        'GBR', 'GRC', 'IRL', 'ISL', 'ITA', 'JPN', 'KOR', 'LUX', 'MEX', 'NLD',
        'NOR', 'NZL', 'PRT', 'SWE', 'TUR', 'USA')


def main(statistics=False):
    table = pwt.load()
    years = list(range(FIRST, LAST + 1))
    block, countries = pwt.sample(table, ('rgdpo', 'pop'), years)

    keep = [i for i, c in enumerate(countries) if c in OECD]
    countries = [countries[i] for i in keep]
    level = (block['rgdpo'] / block['pop'])[:, keep]

    logged = np.log(level[0, :])
    rates = pwt.growth_rates(level, years)
    beta, var, tstat = pwt.ols(logged, rates)
    limits = scatter.bounds(logged, rates, right=0.3)

    write_tikz(TIKZ / ('oecd-%d-%d.tex' % (FIRST, LAST)),
               scatter.figure(limits,
                              'Logarithme du PIB par tête en %d' % FIRST,
                              'Taux de croissance',
                              countries, logged, rates,
                              regression=scatter.regression_line(
                                  beta, limits['xmin'], limits['xmax'])))

    if statistics:
        print('Nombre de pays de l\'OCDE observés entre %d et %d : %d'
              % (FIRST, LAST, len(countries)))
        low, high = int(np.argmin(rates)), int(np.argmax(rates))
        print('Croissance minimale : %.5g%% (%s)' % (rates[low], countries[low]))
        print('Croissance maximale : %.5g%% (%s)' % (rates[high], countries[high]))
        for label, row in (('%d' % FIRST, level[0, :]), ('%d' % LAST, level[-1, :])):
            poor, rich = int(np.argmin(row)), int(np.argmax(row))
            print('En %s : le plus pauvre est %s (%.6g$), le plus riche %s (%.6g$), '
                  'facteur %.5g'
                  % (label, countries[poor], row[poor], countries[rich], row[rich],
                     row[rich] / row[poor]))
        print('Croissance moyenne : %.5g%%' % rates.mean())
        print('Écart type du log du PIB par tête en %d : %.5g' % (FIRST, np.std(logged)))
        print('Écart type du log du PIB par tête en %d : %.5g'
              % (LAST, np.std(np.log(level[-1, :]))))
        print('Régression : constante %.6g, pente %.6g, V[pente] = %.6g, t = %.6g'
              % (beta[0], beta[1], var, tstat))
        print('Étendue des données : x ∈ [%.4g, %.4g], y ∈ [%.4g, %.4g]'
              % (logged.min(), logged.max(), rates.min(), rates.max()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche les statistiques citées dans les transparents')
    main(**vars(parser.parse_args()))
