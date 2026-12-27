.PHONY: all analysis test paper
all: test paper

analysis:
	python3 reproduce.py
	python3 assemble.py

test: analysis
	python3 -m unittest -v

paper: analysis
	pdflatex -halt-on-error -interaction=nonstopmode -output-directory=paper paper/main.tex
	pdflatex -halt-on-error -interaction=nonstopmode -output-directory=paper paper/main.tex
