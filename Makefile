PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)

.PHONY: help setup test lint demo-contexto demo-mcp demo-ci demo-local demo clean

help:
	@echo "Alvos disponiveis:"
	@echo "  make setup         cria .venv e instala dependencias"
	@echo "  make test          roda pytest"
	@echo "  make lint          roda ruff check + format --check"
	@echo "  make demo-contexto modulo 1: relatorio de tokens"
	@echo "  make demo-mcp      modulo 2: chama as ferramentas do servidor MCP"
	@echo "  make demo-ci       modulo 3: valida workflows e mostra o roteiro do PR"
	@echo "  make demo-local    modulo 4: benchmark Ollama vs nuvem (nuvem opcional)"
	@echo "  make demo          roda todos os modulos em sequencia"

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e ".[dev]"
	@echo "Ambiente pronto. Ative com: source .venv/bin/activate"

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

demo-contexto:
	$(PYTHON) contexto/token_report.py

demo-mcp:
	$(PYTHON) mcp/demo.py

demo-ci:
	$(PYTHON) tools/validar_workflows.py

demo-local:
	$(PYTHON) local/benchmark.py

demo: demo-contexto demo-mcp demo-ci demo-local

clean:
	rm -rf .venv .pytest_cache .ruff_cache build dist *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
