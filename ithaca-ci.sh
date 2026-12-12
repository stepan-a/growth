#!/bin/bash
#
# Construction et mise en ligne, lancées sur puck par le hook post-receive à
# chaque push sur master. L'arbre de travail du dépôt de puck est conservé
# d'un push à l'autre : l'environnement virtuel et les classeurs PWT et
# Maddison (data/*.xlsx) ne sont donc créés ou téléchargés qu'une fois.
set -e

TARGET="/puck/www/le-mans.adjemian.eu/croissance"

# Le hook hérite de GIT_DIR=. (relatif à .git/) puis se place dans l'arbre de
# travail : ce GIT_DIR ne désigne alors plus le dépôt.
unset GIT_DIR GIT_WORK_TREE

make all
make publish WWW="$TARGET"

echo "Déployé sur $TARGET"
