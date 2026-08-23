#!/usr/bin/env python3
"""Ratio capital sur production dans le monde (Penn World Table).

Produit ``tikz/world-k-y-ratios-1960-2000.tex`` : le ratio K/Y moyen sur la
période, porté contre le logarithme du PIB par tête initial. La ligne rouge
en pointillés rappelle le niveau unitaire.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import TIKZ, pwt
from growth.writers import coord, write_tikz

FIRST, LAST = 1960, 2023

#: Bornes retenues à la main : l'axe des ordonnées part de zéro, et la borne
#: droite laisse la place aux étiquettes de pays.
LIMITS = dict(xmin='6.3', xmax='10.6', ymin='0', ymax='15')

TEMPLATE = """\\begin{tikzpicture}[scale=1.3]

  \\begin{axis}[
    enlargelimits=false,
    color=blue!30!black,
    scale=1,
    xmin=%(xmin)s,
    xmax=%(xmax)s,
    xlabel style={font=\\color{white!15!black}},
    xlabel={Logarithme du PIB par tête en %(first)d (US\\$ 2021)},
    ymin=%(ymin)s,
    ymax=%(ymax)s,
    title=\\small{Ratio $\\nicefrac{K}{Y}$ moyen dans le monde (%(first)d-%(last)d)},
    axis background/.style={fill=white}]
%(nodes)s
    \\addplot[draw=red, thin, dashed] coordinates {
      (%(xmin)s, 1)
      (%(xmax)s, 1)};
  \\end{axis}
\\end{tikzpicture}"""


def main(statistics=False):
    table = pwt.load()
    years = list(range(FIRST, LAST + 1))
    block, countries = pwt.sample(table, ('rgdpna', 'rnna', 'rgdpo', 'pop'), years)

    logged = np.log((block['rgdpo'] / block['pop'])[0, :])
    ratio = (block['rnna'] / block['rgdpna']).mean(axis=0)

    nodes = '\n'.join(
        '    \\node[right, align=left]\n    at (axis cs:%s,%s) {%s};'
        % (coord(x), coord(k), code)
        for code, x, k in zip(countries, logged, ratio))

    write_tikz(TIKZ / ('world-k-y-ratios-%d-%d.tex' % (FIRST, LAST)),
               TEMPLATE % dict(LIMITS, first=FIRST, last=LAST, nodes=nodes))

    if statistics:
        print('Nombre de pays observés entre %d et %d : %d' % (FIRST, LAST, len(countries)))
        print('Ratio K/Y moyen : %.4g (médiane %.4g)' % (ratio.mean(), np.median(ratio)))
        print('Part des pays dont le ratio dépasse 1 : %.3g%%' % (100.0 * (ratio > 1).mean()))
        print('Étendue des données : x ∈ [%.4g, %.4g], K/Y ∈ [%.4g, %.4g]'
              % (logged.min(), logged.max(), ratio.min(), ratio.max()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche quelques statistiques descriptives')
    main(**vars(parser.parse_args()))
