"""Boîte à outils commune aux scripts de préparation des données et des figures.

Lecture des bases de données, estimation de densité et écriture des
fichiers consommés par pgfplots.
"""

from pathlib import Path

#: Racine du dépôt (``routines/growth/__init__.py`` → deux niveaux au dessus).
ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / 'data'
TIKZ = ROOT / 'tikz'
PGF = ROOT / 'pgf'
IMG = ROOT / 'img'
