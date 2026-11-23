#################################################################################
# GLOBALS                                                                       #
#################################################################################

PROJECT_NAME = RendimientoBachoco
PYTHON_VERSION = 3.12
PYTHON_INTERPRETER = python

#################################################################################
# COMMANDS                                                                      #
#################################################################################


## Install Python dependencies
.PHONY: requirements
requirements:
	uv sync
	uv add --dev regex
	uv add --dev seaborn
	uv add --dev sweetviz
	uv add --dev fonttools
	



## Delete all compiled Python files
.PHONY: clean
clean:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete


## Lint using ruff (use `make format` to do formatting)
.PHONY: lint
lint:
	ruff format --check
	ruff check

## Format source code with ruff
.PHONY: format
format:
	ruff check --fix
	ruff format





## Set up Python interpreter environment
.PHONY: create_environment
create_environment:
	uv venv --python $(PYTHON_VERSION)
	@echo ">>> New uv virtual environment created. Activate with:"
	@echo ">>> Windows: .\\\\.venv\\\\Scripts\\\\activate"
	@echo ">>> Unix/macOS: source ./.venv/bin/activate"

.PHONY: run_env
run_env:
	source ./.venv/bin/activate
	
## Create a jupyter kernel for data exploration
.PHONY: kernel
kernel:
	uv add --dev ipykernel jupyter
	uv run python -m ipykernel install --user --name=$(PROJECT_NAME)
	uv run jupyter notebook



#################################################################################
# PROJECT RULES                                                                 #
#################################################################################


## Make dataset
.PHONY: data
data: requirements
	uv run python rendimiento_bachoco/dataset.py


## Download, process and validate CONASAMI minimum wage
.PHONY: data_conasami
data_conasami:
	uv run python rendimiento_bachoco/dataset.py --only conasami


## Download, process and validate World Bank grain prices (Pink Sheet) and USD/MXN
.PHONY: data_pinksheet
data_pinksheet:
	uv run python rendimiento_bachoco/dataset.py --only pinksheet


## Download, process and validate USDA FAS PSD grain balances
.PHONY: data_psd
data_psd:
	uv run python rendimiento_bachoco/dataset.py --only psd


## Download, process and validate FAOSTAT food balance sheets (kcal and self-sufficiency)
.PHONY: data_fbs
data_fbs:
	uv run python rendimiento_bachoco/dataset.py --only fbs


## Download, process and validate PROFECO tortilla prices (~7 min)
.PHONY: data_profeco
data_profeco:
	uv run python rendimiento_bachoco/dataset.py --only profeco


## Download, process and validate ENIGH tortilla spending
.PHONY: data_enigh
data_enigh:
	uv run python rendimiento_bachoco/dataset.py --only enigh


## Download, process and validate INEGI INPC (índice general)
.PHONY: data_inpc
data_inpc:
	uv run python rendimiento_bachoco/dataset.py --only inpc


## Transform SNIIM raw HTML into a tidy monthly CSV
.PHONY: process_sniim
process_sniim:
	uv run python rendimiento_bachoco/process_sniim.py


#################################################################################
# Self Documenting Commands                                                     #
#################################################################################

.DEFAULT_GOAL := help

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n'.join([line for line in sys.stdin]); \
matches = re.findall(r'\n## (.*)\n[\s\S]+?\n([a-zA-Z_-]+):', lines); \
print('Available rules:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

help:
	@$(PYTHON_INTERPRETER) -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)

## Regenera las figuras de la historia de datos 1
.PHONY: historia1
historia1:
	uv run python -m rendimiento_bachoco.historia1


## Regenera las figuras de la historia de datos 2
.PHONY: historia2
historia2:
	uv run python -m rendimiento_bachoco.historia2


## Regenera las figuras de la historia de datos 3
.PHONY: historia3
historia3:
	uv run python -m rendimiento_bachoco.historia3
