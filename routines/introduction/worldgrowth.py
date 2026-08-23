#!/usr/bin/env python3
"""Croissance et condition initiale dans le monde (Penn World Table).

Produit trois nuages de points « taux de croissance annuel moyen contre
logarithme du PIB par tête initial »~:

- ``tikz/world-1950-2023.tex`` — petit échantillon (55 nations) ;
- ``tikz/world-1960-2023.tex`` — grand échantillon (111 nations) ;
- ``tikz/world-1960-2023-with-regression.tex`` — le même, avec la droite de
  régression utilisée au chapitre sur la convergence.

Affiche également les statistiques citées dans les transparents.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import TIKZ, pwt, scatter
from growth.writers import write_tikz

SOURCE = 'Penn World Table 11.0.'

SMALL = dict(first=1950, last=2023)
LARGE = dict(first=1960, last=2023)

#: Seuils de commentaire des transparents.
DISASTER, MIRACLE = 0.0, 5.0


def compute(table, first, last):
    """Condition initiale et croissance moyenne sur l'échantillon équilibré."""
    years = list(range(first, last + 1))
    block, countries = pwt.sample(table, ('rgdpo', 'pop'), years)
    level = block['rgdpo'] / block['pop']
    return countries, level, np.log(level[0, :]), pwt.growth_rates(level, years)


def describe(countries, level, logged, rates, first, last):
    print('Nombre de pays observés entre %d et %d : %d' % (first, last, len(countries)))

    low, high = int(np.argmin(rates)), int(np.argmax(rates))
    print('Croissance minimale : %.5g%% (%s)' % (rates[low], countries[low]))
    print('Croissance maximale : %.5g%% (%s)' % (rates[high], countries[high]))

    for label, row in (('%d' % first, level[0, :]), ('%d' % last, level[-1, :])):
        poor, rich = int(np.argmin(row)), int(np.argmax(row))
        print('En %s : le plus pauvre est %s (%.6g$), le plus riche %s (%.6g$), '
              'facteur %.5g'
              % (label, countries[poor], row[poor], countries[rich], row[rich],
                 row[rich] / row[poor]))

    disasters = [(c, g) for c, g in zip(countries, rates) if g < DISASTER]
    miracles = [(c, g) for c, g in zip(countries, rates) if g > MIRACLE]
    print('Désastres : ' + ', '.join('%s (%.2g%%)' % cg for cg in disasters))
    print('Miracles : ' + ', '.join('%s (%.2g%%)' % cg for cg in miracles))

    print('Croissance moyenne : %.5g%%' % rates.mean())
    print('Écart type du log du PIB par tête en %d : %.5g' % (first, np.std(np.log(level[0, :]))))
    print('Écart type du log du PIB par tête en %d : %.5g' % (last, np.std(np.log(level[-1, :]))))
    print('Étendue des données : x ∈ [%.4g, %.4g], y ∈ [%.4g, %.4g]'
          % (logged.min(), logged.max(), rates.min(), rates.max()))


def main(statistics=False):
    table = pwt.load()

    for spec in (SMALL, LARGE):
        countries, level, logged, rates = compute(table, spec['first'], spec['last'])
        write_tikz(TIKZ / ('world-%d-%d.tex' % (spec['first'], spec['last'])),
                   scatter.figure(scatter.bounds(logged, rates),
                                  'Logarithme du PIB par tête en %d' % spec['first'],
                                  'Taux de croissance',
                                  countries, logged, rates,
                                  source=SOURCE, wrap=True))
        if statistics:
            print('=== échantillon %d-%d' % (spec['first'], spec['last']))
            describe(countries, level, logged, rates, spec['first'], spec['last'])

    # Variante annotée de la droite de régression, utilisée au chapitre 2.
    countries, level, logged, rates = compute(table, LARGE['first'], LARGE['last'])
    beta, var, tstat = pwt.ols(logged, rates)
    limits = scatter.bounds(logged, rates)
    write_tikz(TIKZ / ('world-%d-%d-with-regression.tex' % (LARGE['first'], LARGE['last'])),
               scatter.figure(limits,
                              'Logarithme du PIB par tête en %d' % LARGE['first'],
                              'Taux de croissance',
                              countries, logged, rates,
                              regression=scatter.regression_line(
                                  beta, limits['xmin'], limits['xmax'])))
    if statistics:
        print('Régression %d-%d : constante %.6g, pente %.6g, V[pente] = %.6g, t = %.6g'
              % (LARGE['first'], LARGE['last'], beta[0], beta[1], var, tstat))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche les statistiques citées dans les transparents')
    main(**vars(parser.parse_args()))
