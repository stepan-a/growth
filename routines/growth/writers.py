"""Écriture des fichiers consommés par pgfplots.

Deux formats de sortie coexistent dans le dépôt~:

- les tableaux ``data/*.dat``, lus par ``\\addplot table`` ;
- les fichiers ``tikz/*.tex``, inclus tels quels par ``\\input``.

Les fonctions ci-dessous reproduisent au caractère près la mise en forme
produite auparavant par MATLAB (``fprintf``) et par ``matlab2tikz``.
"""


def matlab_d(x):
    """Reproduit la conversion ``%d`` de ``fprintf`` appliquée à un double.

    MATLAB n'écrit un entier décimal que si la valeur est entière ; sinon il
    bascule silencieusement en notation exponentielle (équivalent de ``%e``).
    Les abscisses des densités estimées en font usage.
    """
    x = float(x)
    return '%d' % int(x) if x.is_integer() else '%e' % x


def write_dat(path, x, y):
    """Écrit un tableau à deux colonnes au format ``'%d \\t %12.8f\\n'``."""
    with open(path, 'w') as fid:
        for xi, yi in zip(x, y):
            fid.write('%s \t %12.8f\n' % (matlab_d(xi), float(yi)))


def coord(v):
    """Formate une coordonnée TikZ : trois décimales, zéros terminaux ôtés.

    C'est l'arrondi qu'appliquait ``matlab2tikz`` aux coordonnées des
    étiquettes de pays (``2.110`` → ``2.11``, ``0.077`` → ``0.077``).
    """
    s = '%.3f' % float(v)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def write_tikz(path, body):
    """Écrit un fichier TikZ (sans saut de ligne terminal, comme l'existant)."""
    with open(path, 'w') as fid:
        fid.write(body)
