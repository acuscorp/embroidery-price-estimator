PYTHON ?= .venv/bin/python

.PHONY: run-local
run-local:
	$(PYTHON) -m streamlit run cotizador_bordados.py
