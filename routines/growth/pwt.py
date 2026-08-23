"""Accès aux Penn World Tables.

Remplace ``routines/pwt/build.m`` (conversion CSV → MAT),
``routines/pwt/makesample.m`` et ``routines/pwt/findmaxlistofcountries.m``.
Le format intermédiaire ``.mat`` disparaît : on lit directement le CSV
produit par ``data/build.py``.
"""

import numpy as np
import pandas as pd

from . import DATA

#: Millésime utilisé par défaut (1950-2023, 185 pays, prix de 2021).
DEFAULT = 'pwt110'


def load(vintage=DEFAULT):
    """Charge un millésime des PWT sous forme de table longue."""
    path = DATA / ('%s.csv' % vintage)
    table = pd.read_csv(path, low_memory=False)
    table['year'] = table['year'].astype(int)
    return table


def panel(table, variable):
    """Réorganise une variable en panneau ``années × pays``.

    Les colonnes sont triées par code ISO, ce que faisait le ``unique`` de
    MATLAB sur un tableau de chaînes.
    """
    wide = table.pivot(index='year', columns='countrycode', values=variable)
    return wide.sort_index().sort_index(axis=1).astype(float)


def make_sample(table, variable, years):
    """Échantillon équilibré sur ``years`` pour ``variable``.

    Reproduit ``makesample.m`` : on ne conserve que les pays pour lesquels la
    variable est renseignée sur **toute** la plage demandée.

    Renvoie ``(valeurs, pays)`` où ``valeurs`` est un tableau
    ``len(years) × len(pays)``.
    """
    years = list(years)
    wide = panel(table, variable)
    available = wide.index
    missing = [y for y in years if y not in available]
    if missing:
        raise ValueError('Années absentes de %s : %s' % (variable, missing))
    block = wide.loc[years]
    block = block.loc[:, block.notna().all(axis=0)]
    return block.to_numpy(dtype=float), list(block.columns)


def sample(table, variables, years):
    """Échantillon équilibré commun à plusieurs variables.

    Les scripts historiques appelaient ``makesample`` une fois par variable
    puis vérifiaient l'égalité des listes de pays ; on impose ici directement
    l'intersection, ce qui est équivalent lorsque les listes coïncident et
    évite un arrêt sur erreur lorsqu'elles diffèrent.
    """
    blocks, lists = {}, []
    for variable in variables:
        values, countries = make_sample(table, variable, years)
        blocks[variable] = (values, countries)
        lists.append(countries)

    common = [c for c in lists[0] if all(c in other for other in lists[1:])]
    out = {}
    for variable, (values, countries) in blocks.items():
        index = [countries.index(c) for c in common]
        out[variable] = values[:, index]
    return out, common


def growth_rates(level, years):
    """Taux de croissance annuel moyen (en %) entre la première et la dernière année."""
    span = years[-1] - years[0]
    return ((level[-1, :] / level[0, :]) ** (1.0 / span) - 1.0) * 100.0


def regress(design, y):
    """Régression de ``y`` sur les colonnes de ``design`` (constante incluse).

    Renvoie ``(beta, variance, tstats, r2)``, où ``variance`` est la matrice de
    variance complète des estimateurs et ``tstats`` le vecteur des statistiques
    de Student. La matrice de variance est celle des transparents :
    ``inv(X'X) · SCR / n`` (normalisation par ``n``, sans correction des degrés
    de liberté). ``r2`` est le coefficient de détermination non ajusté.

    Généralise ``ols``, qui n'admet qu'un seul régresseur, pour la réplication
    de Mankiw, Romer et Weil (chapitre 2).
    """
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    residuals = y - design @ beta
    n = len(y)
    variance = np.linalg.inv(design.T @ design) * (residuals @ residuals) / n
    tstats = beta / np.sqrt(np.diag(variance))
    return beta, variance, tstats, 1.0 - residuals.var() / y.var()


def ols(x, y):
    """Régression de ``y`` sur une constante et ``x``.

    Renvoie ``(beta, var, tstat)``, où ``var`` est la variance estimée de la
    pente. La matrice de variance est celle des transparents :
    ``inv(X'X) · SCR / n`` (normalisation par ``n``, sans correction des
    degrés de liberté).
    """
    beta, variance, tstats, _ = regress(np.column_stack([np.ones(len(x)), x]), y)
    return beta, variance[1, 1], tstats[1]
