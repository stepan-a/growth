"""Gabarits des nuages de points « croissance contre condition initiale ».

Ces figures étaient produites par ``matlab2tikz`` puis retouchées à la main
(note de source, couleurs, bornes d'axes) ; les gabarits ci-dessous
reprennent la mise en forme retouchée.

Les bornes d'axes sont calculées par ``bounds`` : l'étendue des données est
arrondie au dixième vers l'extérieur, puis élargie à droite pour laisser la
place aux étiquettes de pays, qui sont ancrées à droite de chaque point.
"""

import math

from .writers import coord


def bounds(x, y, right=0.4, pad=0.2):
    """Bornes d'axes d'un nuage étiqueté.

    ``right`` réserve la place des étiquettes au delà du point le plus à
    droite ; ``pad`` desserre les bornes verticales.
    """
    def down(v):
        return math.floor(v * 10.0) / 10.0

    def up(v):
        return math.ceil(v * 10.0) / 10.0

    return dict(xmin=coord(down(min(x))), xmax=coord(up(max(x)) + right),
                ymin=coord(down(min(y)) - pad), ymax=coord(up(max(y)) + pad))

SOURCE_NOTE = """
\\node[anchor=north east, font=\\tiny, text=black!60, yshift=-1mm]
at (current axis.outer south east) {Source~: %s};

"""

AXIS_OPTIONS = """enlargelimits=false, color=blue!30!black,
scale=1,
xmin=%(xmin)s,
xmax=%(xmax)s,
xlabel style={font=\\color{white!15!black}},
xlabel={%(xlabel)s},
ymin=%(ymin)s,
ymax=%(ymax)s,
ylabel style={font=\\color{white!15!black}},
ylabel={%(ylabel)s},
axis background/.style={fill=white}
"""


def regression_line(beta, xmin, xmax, style='draw=red, thick, smooth, samples=2'):
    """Droite de régression tracée comme une fonction de ``x``."""
    sign = '-' if beta[1] < 0 else '+'
    return ('\\addplot[%s, domain=%s:%s]{%.4f%s%.4f*x} ;'
            % (style, xmin, xmax, beta[0], sign, abs(beta[1])))


def nodes(codes, x, y, indent='', wrap=False):
    """Étiquettes de pays positionnées en coordonnées de l'axe."""
    lines = []
    for code, xi, yi in zip(codes, x, y):
        head = '%s\\node[right, align=left]' % indent
        tail = 'at (axis cs:%s,%s) {%s};' % (coord(xi), coord(yi), code)
        lines.append('%s\n%s%s' % (head, indent, tail) if wrap else '%s %s' % (head, tail))
    return '\n'.join(lines)


def figure(limits, xlabel, ylabel, codes, x, y,
           regression=None, source=None, wrap=False):
    """Assemble un nuage de points au format des figures existantes."""
    options = AXIS_OPTIONS % dict(limits, xlabel=xlabel, ylabel=ylabel)

    body = ['\\begin{tikzpicture}',
            '\\tikzstyle{every node}=[font=\\tiny]',
            '\\begin{axis}[',
            options + ']']
    if regression is not None:
        body.append(regression)
    body.append(nodes(codes, x, y, wrap=wrap))
    body.append('\\end{axis}')

    out = '\n'.join(body) + '\n'
    if source is not None:
        out += SOURCE_NOTE % source
    return out + '\\end{tikzpicture}%'
