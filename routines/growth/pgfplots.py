"""Écriture de figures pgfplots simples (courbes paramétriques).

Utilisé par les figures du TD 2, auparavant produites par ``matlab2tikz``.
Les courbes sont exportées sous forme de tables de coordonnées plutôt que
d'expressions : le rendu ne dépend alors pas de l'analyseur mathématique de
pgf, et reste identique aux figures d'origine.
"""


def number(value):
    """Format numérique de ``matlab2tikz`` (quinze chiffres significatifs)."""
    return '%.15g' % float(value)


def header(script):
    """Bandeau rappelant que la figure est engendrée."""
    return ('%% Figure engendrée par %s — ne pas éditer à la main.\n' % script)


def axis(options, content):
    """Enveloppe ``tikzpicture``/``axis``."""
    body = ',\n'.join(options)
    return ('\\begin{tikzpicture}\n\\begin{axis}[%%\n%s\n]\n%s\n'
            '\\end{axis}\n\\end{tikzpicture}%%' % (body, content))


def curve(x, y, options, label=None):
    """``\\addplot`` alimenté par une table de coordonnées."""
    rows = '\n'.join('%s %s' % (number(a), number(b)) for a, b in zip(x, y))
    tail = ' node[right] {%s}' % label if label else ''
    return ('\\addplot [\n%s\n]\ntable{\n%s\n}%s;'
            % (',\n'.join(options), rows, tail))


def segment(x, y, options, label=None):
    """Trait droit joignant deux points."""
    return curve(x, y, options, label)


def node(x, y, text, anchor='right'):
    """Étiquette positionnée en coordonnées de l'axe."""
    style = '%s, inner sep=0mm, text=black' % anchor if anchor else 'inner sep=0mm, text=black'
    return ('\\node[%s]\nat (axis cs:%s, %s, 0) {%s};'
            % (style, number(x), number(y), text))
