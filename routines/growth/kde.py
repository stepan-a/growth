"""Estimation non paramétrique de densité par noyau.

Portage de ``routines/kde/kdens.m`` et ``routines/kde/obandwidth.m``
(eux-mêmes adaptés de la boîte à outils *stixbox* d'Anders Holtsberg via
Dynare). L'algorithme est reproduit à l'identique — regroupement linéaire des
observations sur une grille puis convolution par FFT — afin que les fichiers
``data/rgdpc-density-*.dat`` restent inchangés.

``scipy.stats.gaussian_kde`` n'est délibérément pas utilisé : il évalue la
somme des noyaux point à point et produirait des valeurs différentes.

Référence : Silverman [1986], *Density estimation for statistics and data
analysis*.
"""

import numpy as np

#: Moments des noyaux implémentés : ``(mu02, mu21)``.
_MOMENTS = {
    'gaussian': (1.0 / (2.0 * np.sqrt(np.pi)), 1.0),
    'uniform': (0.5, 1.0 / 3.0),
    'triangle': (2.0 / 3.0, 1.0 / 6.0),
    'epanechnikov': (3.0 / 5.0, 1.0 / 5.0),
    'quartic': (15.0 / 21.0, 1.0 / 7.0),
    'triweight': (350.0 / 429.0, 1.0 / 9.0),
    'cosinus': (np.pi ** 2 / 16.0, (np.pi ** 2 - 8.0) / np.pi ** 2),
}


def _kernel(name):
    if name == 'gaussian':
        return lambda x: np.exp(-0.5 * x ** 2) / np.sqrt(2.0 * np.pi)
    if name == 'uniform':
        return lambda x: 0.5 * (np.abs(x) <= 1)
    if name == 'triangle':
        return lambda x: (1.0 - np.abs(x)) * (np.abs(x) <= 1)
    if name == 'epanechnikov':
        return lambda x: 0.75 * (1.0 - x ** 2) * (np.abs(x) <= 1)
    if name == 'quartic':
        return lambda x: 0.9375 * (1.0 - x ** 2) ** 2 * (np.abs(x) <= 1)
    if name == 'triweight':
        return lambda x: 1.09375 * (1.0 - x ** 2) ** 3 * (np.abs(x) <= 1)
    if name == 'cosinus':
        return lambda x: (np.pi / 4.0) * np.cos((np.pi / 2.0) * x) * (np.abs(x) <= 1)
    raise ValueError('Noyau inconnu : %s' % name)


def bandwidth(data, kernel='gaussian'):
    """Fenêtre optimale au sens de la règle empirique de Silverman [1986].

    Correspond à ``obandwidth(data, 0, kernel)``. L'écart type est celui de
    MATLAB (normalisation par ``n-1``).
    """
    data = np.asarray(data, dtype=float).ravel()
    n = data.size
    mu02, mu21 = _MOMENTS[kernel]
    sigma = np.std(data, ddof=1)
    return 2.0 * sigma * (np.sqrt(np.pi) * mu02 / (12.0 * mu21 ** 2 * n)) ** 0.2


def density(data, m, h, kernel='gaussian'):
    """Densité estimée sur ``m`` points (``m`` doit être une puissance de deux).

    Correspond à ``kdens(data, m, h, kernel)``. Renvoie ``(abscisses, f)``.
    """
    data = np.asarray(data, dtype=float).ravel()
    n = data.size

    if m & (m - 1):
        raise ValueError('Le nombre de points de la grille doit être une puissance de 2.')

    lower = data.min() - (data.max() - data.min()) / 3.0
    upper = data.max() + (data.max() - data.min()) / 3.0
    abscissa = np.linspace(lower, upper, m)
    inc = abscissa[1] - abscissa[0]

    # Regroupement linéaire des observations sur la grille.
    counts = np.zeros(m)
    scaled = (data - lower) / (upper - lower) * m
    for value in scaled:
        index = int(np.floor(value))
        weight = value - index
        counts[index] += 1.0 - weight
        counts[index + 1] += weight

    grid = np.arange(-m, m) * inc
    weights = _kernel(kernel)(grid / h)
    weights = weights / (weights.sum() * inc * n)

    padded = np.concatenate([counts, np.zeros(m)])
    f = np.fft.ifft(np.fft.fft(np.fft.fftshift(weights)) * np.fft.fft(padded))
    return abscissa, np.real(f[:m])
