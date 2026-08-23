ROOT_PATH = .

# Interpréteur de l'environnement virtuel du dépôt (cf. requirements.txt).
PY = .venv/bin/python3

# Témoin de fraîcheur de l'environnement : « .venv/bin/python3 » est un lien
# symbolique vers l'interpréteur système, qu'on ne peut pas dater soi-même.
VENV = .venv/.stamp

.PHONY: all push venv data tikz pgf cours td-build ds-build \
        clean-all data-clean td-clean ds-clean cours-clean

all: data tikz pgf td-build ds-build cours

data: data/fra_logged_rgdp_per_capita2.dat \
      data/gbr_logged_rgdp_per_capita.dat \
      data/usa_logged_rgdp_per_capita2.dat \
      data/rgdpc-density-1960.dat \
      data/fra_logged_population.dat \
      data/fra_k_over_y_ratio.dat

tikz: tikz/world-1960-2023.tex \
      tikz/oecd-1950-2023.tex \
      tikz/world-k-y-ratios-1960-2023.tex \
      tikz/fra-population-growth.tex

pgf: pgf/mrw-transition.pgf

venv: $(VENV)

# ----------------------------------------------------------------------------
# Environnement Python
# ----------------------------------------------------------------------------

$(VENV): requirements.txt
	@echo "Création de l'environnement virtuel Python..."
	@python3 -m venv .venv
	@.venv/bin/pip install --quiet --upgrade pip
	@.venv/bin/pip install --quiet --requirement requirements.txt
	@touch $@

# ----------------------------------------------------------------------------
# Bases de données
# ----------------------------------------------------------------------------

data/pwt110.csv data/mpd2023.csv &: data/build.py | $(VENV)
	@echo "Téléchargement des bases PWT et Maddison, conversion en CSV..."
	@$(PY) data/build.py

# ----------------------------------------------------------------------------
# Séries exportées vers pgfplots
# ----------------------------------------------------------------------------

data/fra_logged_rgdp_per_capita2.dat: data/mpd2023.csv routines/introduction/fra_logged_rgdp_per_capita.py | $(VENV)
	@echo "Préparation des séries historiques pour la France..."
	@$(PY) routines/introduction/fra_logged_rgdp_per_capita.py

data/gbr_logged_rgdp_per_capita.dat: data/mpd2023.csv routines/introduction/gbr_logged_rgdp_per_capita.py | $(VENV)
	@echo "Préparation des séries historiques pour le Royaume-Uni..."
	@$(PY) routines/introduction/gbr_logged_rgdp_per_capita.py

data/usa_logged_rgdp_per_capita2.dat: data/mpd2023.csv routines/introduction/usa_logged_rgdp_per_capita.py | $(VENV)
	@echo "Préparation des séries historiques pour les États-Unis..."
	@$(PY) routines/introduction/usa_logged_rgdp_per_capita.py

data/rgdpc-density-1960.dat data/rgdpc-density-2000.dat data/rgdpc-density-2023.dat &: data/pwt110.csv routines/introduction/rgdppcdensity.py | $(VENV)
	@echo "Estimation des densités du PIB par tête (1960, 2000, 2023)..."
	@$(PY) routines/introduction/rgdppcdensity.py

data/fra_logged_population.dat data/fra_population_growth.dat tikz/fra-population-growth.tex &: data/mpd2023.csv routines/chapitre-1/fra_population_growth.py | $(VENV)
	@echo "Préparation des séries démographiques pour la France..."
	@$(PY) routines/chapitre-1/fra_population_growth.py

data/fra_k_over_y_ratio.dat: data/pwt110.csv routines/chapitre-1/fra_k_over_y_ratio.py | $(VENV)
	@echo "Préparation du ratio K/Y en France..."
	@$(PY) routines/chapitre-1/fra_k_over_y_ratio.py

# ----------------------------------------------------------------------------
# Figures TikZ engendrées
# ----------------------------------------------------------------------------

tikz/world-1950-2023.tex tikz/world-1960-2023.tex tikz/world-1960-2023-with-regression.tex &: data/pwt110.csv routines/introduction/worldgrowth.py | $(VENV)
	@echo "Construction des nuages croissance/condition initiale..."
	@$(PY) routines/introduction/worldgrowth.py

tikz/oecd-1950-2023.tex: data/pwt110.csv routines/chapitre-2/oecdgrowth.py | $(VENV)
	@echo "Construction du nuage de convergence des pays de l'OCDE..."
	@$(PY) routines/chapitre-2/oecdgrowth.py

tikz/world-k-y-ratios-1960-2023.tex: data/pwt110.csv routines/chapitre-1/world_k_over_y_ratios.py | $(VENV)
	@echo "Construction du nuage des ratios K/Y dans le monde..."
	@$(PY) routines/chapitre-1/world_k_over_y_ratios.py

pgf/mrw-transition.pgf: routines/chapitre-4/mrw-transition.py | $(VENV)
	@echo "Construction de la transition du modèle de Mankiw, Romer et Weil..."
	@$(PY) routines/chapitre-4/mrw-transition.py

# ----------------------------------------------------------------------------
# Documents
# ----------------------------------------------------------------------------

td-build:
	$(MAKE) -C $(ROOT_PATH)/td all

ds-build:
	$(MAKE) -C $(ROOT_PATH)/ds all

cours: data tikz pgf
	$(MAKE) -C $(ROOT_PATH)/cours all

td-clean:
	$(MAKE) -C $(ROOT_PATH)/td clean-all

ds-clean:
	$(MAKE) -C $(ROOT_PATH)/ds clean-all

cours-clean:
	$(MAKE) -C $(ROOT_PATH)/cours clean-all

data-clean:
	rm -f data/*.dat data/*.xlsx data/*.csv

clean-all: td-clean ds-clean cours-clean data-clean

push: all
	rsync -vz --progress cours/introduction.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/cours/introduction.pdf
	rsync -vz --progress cours/solow.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/cours/chapitre-1-solow.pdf
	rsync -vz --progress cours/convergence.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/cours/chapitre-2-convergence.pdf
	rsync -vz --progress cours/education.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/cours/chapitre-3-education.pdf
	rsync -vz --progress ds/partiel-2013.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/partiel-2014.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/partiel-2018.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/partiel-2018.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/correction-partiel-2013.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/correction-partiel-2014.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/correction-partiel-2018.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/correction-rattrapage-2026-0.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/correction-rattrapage-2026.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/rattrapage-2026-0.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress ds/rattrapage-2026.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/exam/
	rsync -vz --progress td/1/td1.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/td/1/
	rsync -vz --progress td/2/td2.pdf puck:/puck//www/le-mans.adjemian.eu/croissance/td/2/
	rsync -vz --progress td/3/td3.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/td/3/
	rsync -vz --progress td/1/correction-td1.pdf puck:/puck//www/le-mans.adjemian.eu/croissance/td/1/
	rsync -vz --progress td/2/correction-td2.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/td/2/
	rsync -vz --progress td/3/correction-td3.pdf puck:/puck/www/le-mans.adjemian.eu/croissance/td/3/
