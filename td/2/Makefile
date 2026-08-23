LATEX = pdflatex

# Interpréteur de l'environnement virtuel du dépôt (cf. requirements.txt).
PY = ../../.venv/bin/python3

FIGURES = fig1.tikz fig2.tikz fig3.tikz fig4.tikz

all: td2.pdf correction-td2.pdf clean

td2.pdf: td2.tex
	while ($(LATEX) td2.tex ; \
	grep -q "Rerun to get cross" td2.log ) do true ; \
	done

correction-td2.pdf: correction-td2.tex $(FIGURES)
	while ($(LATEX) correction-td2.tex ; \
	grep -q "Rerun to get cross" correction-td2.log ) do true ; \
	done

# Les quatre figures du corrigé sont engendrées par des scripts Python.
fig%.tikz: py/fig%.py py/solow.py
	$(PY) py/fig$*.py

clean:
	rm -rf *.aux
	rm -rf *.log

clean-all: clean
	rm -f *.pdf

.PHONY: all clean clean-all
