#!/usr/bin/env python3
"""La règle d'or confrontée aux données (Penn World Table).

Produit ``tikz/golden-rule-1960-2023.tex`` : le ratio capital/production
observé, porté contre le ratio qu'imposerait la règle d'or. La règle d'or
égalise la productivité marginale du capital nette de la dépréciation au taux
de croissance de l'économie, $f'(\\hat k) - \\delta = n + x$, soit sous une
technologie Cobb-Douglas $\\alpha\\,\\hat y/\\hat k = n+x+\\delta$, c'est-à-dire
un ratio capital/production égal à $\\alpha/(n+x+\\delta)$.

Les pays sous la première bissectrice sont en sous-accumulation.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import TIKZ, pwt
from growth.writers import coord, write_tikz

FIRST, LAST = 1960, 2023

#: Bornes retenues à la main : la première bissectrice traverse le cadre, et
#: la borne droite laisse la place aux étiquettes de pays.
LIMITS = dict(xmin='2', xmax='13.5', ymin='0', ymax='15')

#: Pays commentés sur le transparent suivant, repérés en rouge dans le nuage.
HIGHLIGHT = ('FRA', 'DEU', 'USA', 'CHN')

TEMPLATE = """\\begin{tikzpicture}
\\tikzstyle{every node}=[font=\\tiny]

  \\begin{axis}[
    enlargelimits=false,
    color=blue!30!black,
    scale=1,
    xmin=%(xmin)s,
    xmax=%(xmax)s,
    xlabel style={font=\\color{white!15!black}},
    xlabel={Ratio $\\nicefrac{K}{Y}$ de la règle d'or, $\\nicefrac{\\alpha}{n+x+\\delta}$},
    ymin=%(ymin)s,
    ymax=%(ymax)s,
    ylabel style={font=\\color{white!15!black}},
    ylabel={Ratio $\\nicefrac{K}{Y}$ observé},
    title=\\small{Règle d'or et accumulation observée (%(first)d-%(last)d)},
    axis background/.style={fill=white}]
    \\addplot[draw=red, thin, dashed] coordinates {
      (%(xmin)s, %(xmin)s)
      (%(xmax)s, %(xmax)s)};
%(nodes)s
  \\end{axis}
\\end{tikzpicture}"""


def calibrate(block, years):
    """Calibration par pays : ``(alpha, delta, n, x, K/Y observé)``."""
    span = years[-1] - years[0]
    alpha = 1.0 - block['labsh'].mean(axis=0)
    delta = block['delta'].mean(axis=0)
    population = block['pop']
    n = (population[-1, :] / population[0, :]) ** (1.0 / span) - 1.0
    per_capita = block['rgdpna'] / population
    x = (per_capita[-1, :] / per_capita[0, :]) ** (1.0 / span) - 1.0
    ratio = (block['rnna'] / block['rgdpna']).mean(axis=0)
    return alpha, delta, n, x, ratio


def mark(code, x, y):
    """Étiquette d'un pays, repérée en rouge s'il est commenté en cours."""
    if code in HIGHLIGHT:
        return ('    \\node[circle, fill=red, inner sep=.7pt]\n'
                '    at (axis cs:%s,%s) {};\n'
                '    \\node[right, align=left, red]\n'
                '    at (axis cs:%s,%s) {%s};'
                % (coord(x), coord(y), coord(x), coord(y), code))
    return ('    \\node[right, align=left]\n    at (axis cs:%s,%s) {%s};'
            % (coord(x), coord(y), code))


def main(statistics=False):
    table = pwt.load()
    years = list(range(FIRST, LAST + 1))
    block, countries = pwt.sample(
        table, ('labsh', 'delta', 'pop', 'rgdpna', 'rnna'), years)

    alpha, delta, n, x, ratio = calibrate(block, years)
    golden = alpha / (n + x + delta)

    nodes = '\n'.join(mark(code, g, k)
                      for code, g, k in zip(countries, golden, ratio))

    write_tikz(TIKZ / ('golden-rule-%d-%d.tex' % (FIRST, LAST)),
               TEMPLATE % dict(LIMITS, first=FIRST, last=LAST, nodes=nodes))

    if statistics:
        under = ratio < golden
        print('Nombre de pays observés entre %d et %d : %d' % (FIRST, LAST, len(countries)))
        print('Élasticité α = 1 - labsh : moyenne %.3g (de %.3g à %.3g)'
              % (alpha.mean(), alpha.min(), alpha.max()))
        print('Taux de dépréciation δ : moyenne %.3g' % delta.mean())
        print('Croissance démographique n : moyenne %.3g' % n.mean())
        print('Progrès technique x : moyenne %.3g' % x.mean())
        print('Ratio K/Y observé : moyenne %.3g (médiane %.3g)'
              % (ratio.mean(), np.median(ratio)))
        print("Ratio K/Y de la règle d'or : moyenne %.3g (médiane %.3g)"
              % (golden.mean(), np.median(golden)))
        print('Pays en sous-accumulation : %d sur %d (%.3g%%)'
              % (under.sum(), len(countries), 100.0 * under.mean()))
        for code in ('FRA', 'DEU', 'USA', 'GBR', 'JPN', 'CHN'):
            if code in countries:
                i = countries.index(code)
                print('  %s : α=%.3g, δ=%.3g, n=%.3g, x=%.3g, K/Y=%.3g, '
                      "règle d'or=%.3g" % (code, alpha[i], delta[i], n[i],
                                           x[i], ratio[i], golden[i]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche quelques statistiques descriptives')
    main(**vars(parser.parse_args()))
