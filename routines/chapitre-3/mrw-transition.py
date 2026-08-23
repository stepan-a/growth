#!/usr/bin/env python3
"""Transition du modèle de Solow augmenté du capital humain.

Produit ``pgf/mrw-transition.pgf`` : la trajectoire de la production par tête
efficace, obtenue en intégrant numériquement le système

    dk/dt = sK·k^α·h^λ - (n+x+δ)·k
    dh/dt = sH·k^α·h^λ - (n+x+δ)·h

à partir d'une condition initiale située dans la région II du diagramme des
phases (capital physique au dessus de sa cible, capital humain au dessous).
La trajectoire de ŷ n'y est pas monotone : l'économie s'éloigne d'abord de son
état stationnaire avant de le rejoindre, ce qui est le propos du transparent
« Dynamique de la production par tête efficace » du chapitre 3.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import odeint

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import PGF

#: Étalonnage du modèle. Les deux taux d'épargne diffèrent, de sorte que les
#: deux stocks n'ont pas la même cible.
ALPHA = LAMBD = .3333333333
SK, SH = .15, .10
N = X = DELTA = .02

#: Condition initiale, en proportion de l'état stationnaire.
K0, H0 = 1.6, 0.6

#: Discrétisation du temps ; seules les cinquante premières années sont
#: portées sur la figure.
HORIZON, PERIODS, WINDOW = 70, 1000, 50


def phiK(h, sK=SK, alpha=ALPHA, lambd=LAMBD, d=N + X + DELTA):
    """Frontière de l'orthant positif $(\\hat h,\\hat k)$ où $\\dot{\\hat k}=0$.

    Fonction monotone croissante et concave, puisque $\\lambda/(1-\\alpha)<1$.
    Au dessous de cette frontière le capital physique par tête efficace croît.
    """
    return (sK / d) ** (1 / (1 - alpha)) * h ** (lambd / (1 - alpha))


def phiH(h, sH=SH, alpha=ALPHA, lambd=LAMBD, d=N + X + DELTA):
    """Frontière de l'orthant positif $(\\hat h,\\hat k)$ où $\\dot{\\hat h}=0$.

    Fonction monotone croissante et convexe, puisque $(1-\\lambda)/\\alpha>1$.
    Au dessus de cette frontière le capital humain par tête efficace croît.
    """
    return (d / sH) ** (1 / alpha) * h ** ((1 - lambd) / alpha)


def dotVariables__(X, t, alpha, lambd, sK, sH, n, x, delta):
    """Système à résoudre, écrit sur les niveaux $(\\hat k,\\hat h)$.

    Il y a peu de chance de parvenir à une solution avec ce système, car
    l'algorithme d'intégration s'aventure dans des régions où les équations ne
    sont pas définies, par exemple avec un stock de capital négatif.
    """
    y = X[0]**alpha * X[1]**lambd
    dX = np.zeros(2)
    dX[0] = sK*y - (n+x+delta)*X[0]
    dX[1] = sH*y - (n+x+delta)*X[1]
    return dX


def dotVariables(X, t, alpha, lambd, sK, sH, n, x, delta):
    """Le même système, écrit sur les logarithmes $(\\log\\hat k,\\log\\hat h)$.

    Équivalent à ``dotVariables__``, mais les variables y parcourent tout
    l'axe réel : le changement de variable règle le problème de domaine de
    définition. En sortie il faut prendre l'exponentielle des trajectoires.
    """
    y = np.exp(X[0])**alpha * np.exp(X[1])**lambd   # ŷ
    dX = np.zeros(2)
    dX[0] = sK*y - (n+x+delta)*np.exp(X[0])         # variation de k̂
    dX[1] = sH*y - (n+x+delta)*np.exp(X[1])         # variation de ĥ
    return dX


def steady_state():
    """État stationnaire non trivial $(\\hat k^\\star,\\hat h^\\star,\\hat y^\\star)$."""
    d = N + X + DELTA
    power = 1 / (1 - ALPHA - LAMBD)
    kstar = (SK**(1 - LAMBD) * SH**LAMBD / d) ** power
    hstar = (SK**ALPHA * SH**(1 - ALPHA) / d) ** power
    return kstar, hstar, kstar**ALPHA * hstar**LAMBD


def region(khat, hhat):
    """Numéro de région du diagramme des phases, au sens du transparent."""
    up = khat < phiK(hhat)          # k̂ croît
    right = khat > phiH(hhat)       # ĥ croît
    return np.where(up & right, 1, np.where(~up & right, 2,
                    np.where(~up & ~right, 3, 4)))


def main(statistics=False):
    kstar, hstar, ystar = steady_state()
    t = np.linspace(0, HORIZON, PERIODS)
    X0 = np.array([np.log(K0 * kstar), np.log(H0 * hstar)])

    paths = odeint(dotVariables, X0, t,
                   args=(ALPHA, LAMBD, SK, SH, N, X, DELTA))
    khat, hhat = np.exp(paths[:, 0]), np.exp(paths[:, 1])
    yhat = khat**ALPHA * hhat**LAMBD

    s = t[t <= WINDOW]
    plt.plot(s, yhat[0:s.size], 'b-')
    plt.plot([0, s[s.size-1]], [ystar, ystar], 'r--')
    plt.savefig(PGF / 'mrw-transition.pgf')

    if statistics:
        regions = region(khat, hhat)
        print('État stationnaire : k* = %.4g, h* = %.4g, y* = %.4g'
              % (kstar, hstar, ystar))
        print('Condition initiale : k(0) = %.3g k*, h(0) = %.3g h*, région %d'
              % (K0, H0, regions[0]))
        switch = np.flatnonzero(regions[1:] != regions[:-1])
        for i in switch:
            print('Passage de la région %d à la région %d vers t = %.3g an(s)'
                  % (regions[i], regions[i+1], t[i+1]))
        low = int(np.argmin(yhat[0:s.size]))
        print('Minimum de ŷ le long de la transition : %.4g en t = %.3g an(s)'
              % (yhat[low], t[low]))
        print('ŷ(0) = %.4g, soit %.3g%% de ŷ*' % (yhat[0], 100*yhat[0]/ystar))
        print('ŷ(%d) = %.4g, soit %.3g%% de ŷ*'
              % (WINDOW, yhat[s.size-1], 100*yhat[s.size-1]/ystar))
        print('Trajectoire de ĥ monotone : %s'
              % ('oui' if np.all(np.diff(hhat) > 0) else 'non'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--statistics', action='store_true',
                        help='affiche les statistiques citées dans les transparents')
    main(**vars(parser.parse_args()))
