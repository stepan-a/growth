#!/usr/bin/env python3
"""Réplication de Mankiw, Romer et Weil (QJE, 1992) sur les Penn World Tables.

Le chapitre reproduit les tableaux 3 et 4 de l'article, estimés sur 1960-1985.
Cette routine refait la régression de convergence conditionnelle sur le
millésime courant des PWT, 1960-2023, et produit :

- ``tikz/mrw-conditional-1960-2023.tex`` — le tableau des coefficients ;
- ``tikz/mrw-partial-1960-2023.tex`` — le nuage de régression partielle, où le
  taux de croissance et la condition initiale sont l'un et l'autre purgés de
  l'hétérogénéité structurelle. C'est l'expérience annoncée au transparent
  « Rattrapage (m) » : la relation décroissante réapparaît une fois contrôlées
  les différences de taux d'épargne et de croissance démographique.

Le modèle empirique est celui du transparent « Un modèle pour tester la
convergence conditionnelle (3) » ::

    g_i = a0 + a1 log y_i(0) + a2 log s_i + a3 log(n_i + x + delta) + u_i

Comme Mankiw, Romer et Weil, on impose ``x + delta = 0,05`` faute d'observer
séparément le progrès technique et la dépréciation, et on approxime le taux
d'épargne par la part de l'investissement dans le PIB.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import TIKZ, pwt, scatter
from growth.writers import coord, write_tikz

sys.path.insert(0, str(Path(__file__).resolve().parent))

from oecdgrowth import convergence_speed

FIRST, LAST = 1960, 2023

#: Somme du progrès technique et du taux de dépréciation imposée par Mankiw,
#: Romer et Weil, faute de pouvoir les identifier séparément.
XDELTA = 0.05

#: Intitulés des régresseurs, dans l'ordre des colonnes de la matrice.
LABELS = ('Constante', '$\\log y_i(0)$', '$\\log s_i$',
          '$\\log(n_i+x+\\delta)$')

TABLE = """\\begin{tabular}{lcc}
  \\toprule
  & Coefficient & Student\\\\
  \\midrule
%(rows)s
  \\bottomrule
\\end{tabular}%%
"""


def sample(table):
    """Échantillon équilibré et régresseurs de la régression conditionnelle."""
    years = list(range(FIRST, LAST + 1))
    block, countries = pwt.sample(table, ('rgdpo', 'pop', 'csh_i'), years)

    level = block['rgdpo'] / block['pop']
    rates = pwt.growth_rates(level, years) / 100.0
    logged = np.log(level[0, :])
    saving = block['csh_i'].mean(axis=0)
    span = LAST - FIRST
    growth = (block['pop'][-1, :] / block['pop'][0, :]) ** (1.0 / span) - 1.0

    # Un taux d'épargne négatif (désépargne moyenne sur soixante ans) n'a pas
    # de logarithme : les pays concernés sortent de l'échantillon.
    keep = saving > 0
    countries = [c for c, k in zip(countries, keep) if k]
    design = np.column_stack([np.ones(keep.sum()), logged[keep],
                              np.log(saving[keep]),
                              np.log(growth[keep] + XDELTA)])
    return countries, design, rates[keep]


def residualise(design, y, keep):
    """Résidus de ``y`` régressé sur les colonnes ``keep`` de ``design``."""
    z = design[:, keep]
    return y - z @ np.linalg.pinv(z) @ y


def main(statistics=False):
    table = pwt.load()
    countries, design, rates = sample(table)
    beta, variance, tstats, r2 = pwt.regress(design, rates)

    rows = '\n'.join(
        '  %s & %.4f & %.2f\\\\' % (label, b, t)
        for label, b, t in zip(LABELS, beta, tstats))
    write_tikz(TIKZ / ('mrw-conditional-%d-%d.tex' % (FIRST, LAST)),
               TABLE % dict(rows=rows))

    # Nuage de régression partielle : on retire de la croissance et de la
    # condition initiale ce que la constante, l'épargne et la démographie
    # expliquent. La pente du nuage est celle de la régression multiple.
    control = (0, 2, 3)
    x = residualise(design, design[:, 1], control)
    y = residualise(design, rates, control) * 100.0
    partial, _, _, _ = pwt.regress(np.column_stack([np.ones(len(y)), x]), y)
    limits = scatter.bounds(x, y, right=0.3)
    write_tikz(TIKZ / ('mrw-partial-%d-%d.tex' % (FIRST, LAST)),
               scatter.figure(limits,
                              'Logarithme du PIB par tête en %d, résiduel' % FIRST,
                              'Taux de croissance, résiduel',
                              countries, x, y,
                              regression=scatter.regression_line(
                                  partial, limits['xmin'], limits['xmax'])))

    if statistics:
        span = LAST - FIRST
        print('Nombre de pays observés entre %d et %d : %d'
              % (FIRST, LAST, len(countries)))
        for label, b, t in zip(LABELS, beta, tstats):
            print('  %-22s %9.4f  (t = %6.2f)' % (label, b, t))
        print('Coefficient de détermination : %.4g' % r2)
        speed = convergence_speed(100.0 * beta[1], span)
        print('Vitesse de convergence déduite : %.4g%% par an, demi-vie %.4g ans'
              % (100.0 * speed, np.log(2.0) / speed))
        restriction = np.array([0.0, 0.0, 1.0, 1.0])
        value = restriction @ beta
        print('Contrainte a2+a3 = 0 : somme %.4f, t = %.4g'
              % (value, value / np.sqrt(restriction @ variance @ restriction)))
        print('Pente du nuage partiel : %.4f (à comparer à %.4f)'
              % (partial[1], 100.0 * beta[1]))
        print('Étendue du nuage partiel : x ∈ [%s, %s], y ∈ [%s, %s]'
              % (coord(x.min()), coord(x.max()), coord(y.min()), coord(y.max())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche les statistiques citées dans les transparents')
    main(**vars(parser.parse_args()))
