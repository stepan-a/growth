"""Accès à la Maddison Project Database."""

import pandas as pd

from . import DATA

#: Millésime utilisé par défaut (jusqu'en 2022, prix de 2011).
DEFAULT = 'mpd2023'


def load(vintage=DEFAULT):
    """Charge un millésime de la base Maddison."""
    table = pd.read_csv(DATA / ('%s.csv' % vintage), low_memory=False)
    table['year'] = table['year'].astype(int)
    return table


def series(table, code, variable, first=None):
    """Extrait ``variable`` pour un pays, à partir de l'année ``first``.

    Renvoie ``(années, valeurs)``. Les observations manquantes sont écartées,
    ce que faisait implicitement MATLAB en n'écrivant que les lignes
    sélectionnées.
    """
    rows = table[table['countrycode'] == code]
    if first is not None:
        rows = rows[rows['year'] >= first]
    rows = rows[['year', variable]].dropna().sort_values('year')
    return rows['year'].to_numpy(dtype=int), rows[variable].to_numpy(dtype=float)
