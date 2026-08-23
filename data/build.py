#!/usr/bin/env python3
"""Téléchargement des bases de données et conversion en CSV.

Deux bases sont nécessaires :

- ``pwt110``  — Penn World Table 11.0 (1950-2023, 185 pays, prix de 2021),
  utilisée pour les comparaisons internationales et les ratios K/Y ;
- ``mpd2023`` — Maddison Project Database 2023 (jusqu'en 2022, prix de 2011),
  d'où proviennent les séries historiques de PIB par tête et la population
  française.

Les fichiers Excel sont récupérés puis convertis en CSV, format lu par les
scripts de préparation des données (``routines/``).
"""

import urllib.error as error
import urllib.request as request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent

#: ``(nom, adresse du classeur, feuille à convertir)``.
DATASETS = (
    ('pwt110', 'https://dataverse.nl/api/access/datafile/554105', 'Data'),
    ('mpd2023', 'https://dataverse.nl/api/access/datafile/421302', 'Full data'),
)


class _KeepRedirect(request.HTTPRedirectHandler):
    """Interrompt la redirection au lieu de la suivre."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def resolve(url):
    """Résout l'adresse de téléchargement effective d'un fichier DataverseNL.

    Le portail place une vérification anti-robot devant les requêtes ``GET``
    de son interface d'accès : elles reviennent avec une page HTML au lieu du
    classeur. Une requête ``HEAD``, elle, n'est pas filtrée et renvoie une
    redirection vers une adresse signée du magasin d'objets, que l'on peut
    alors télécharger directement.
    """
    opener = request.build_opener(_KeepRedirect)
    try:
        with opener.open(request.Request(url, method='HEAD')) as response:
            return response.headers.get('Location') or url
    except error.HTTPError as failure:
        return failure.headers.get('Location') or url


def fetch(name, url, sheet):
    """Télécharge un classeur et en extrait une feuille au format CSV."""
    workbook = HERE / ('%s.xlsx' % name)
    if not workbook.exists():
        print('Téléchargement de %s…' % name)
        with request.urlopen(resolve(url)) as response:
            workbook.write_bytes(response.read())

    print('Conversion de %s en CSV…' % workbook.name)
    data = pd.read_excel(workbook, sheet, dtype=str, index_col=None)
    data.to_csv(HERE / ('%s.csv' % name), encoding='utf-8', index=False)


def main():
    for dataset in DATASETS:
        fetch(*dataset)


if __name__ == '__main__':
    main()
