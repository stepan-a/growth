"""Étalonnage commun aux figures du TD 2 et amorçage du chemin d'import."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIGURES = HERE.parent

sys.path.insert(0, str(ROOT / 'routines'))

#: Paramètres profonds du modèle de Solow utilisés dans le TD.
ALPHA = .33
DELTA = .02
N = .02

#: Options d'axes communes aux quatre figures.
AXIS = ['width=\\figurewidth',
        'height=\\figureheight',
        'clip=false',
        'scale only axis']

BLACK = ['color=black', 'solid', 'forget plot']
THICK = ['color=black', 'solid', 'line width=2.0pt', 'forget plot']
THICK_RED = ['color=red', 'solid', 'line width=2.0pt', 'forget plot']
DASHED = ['color=black', 'dashed', 'forget plot']
DASHED_RED = ['color=red', 'dashed', 'forget plot']
MARKS = ['color=black', 'only marks', 'mark=triangle',
         'mark options={solid,rotate=270}', 'forget plot']


def write(name, body):
    """Écrit la figure dans ``td/2/<name>``."""
    (FIGURES / name).write_text(body)
