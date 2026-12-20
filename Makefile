PYTHON      = $(VENV)/bin/python
UV			= $(VENV)/bin/uv
MAIN        = a_maze_ing.py
CONFIG      = config.txt
VENV		= .venv


$(UV):
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install uv


install: $(UV)
	$(UV) sync

run: install
	$(PYTHON) $(MAIN) $(CONFIG)

debug: install
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

build: install
	rm -rf dist
	$(UV) build --wheel
	cp dist/mazegen-*.whl .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf dist

fclean: clean
	rm -rf .venv output.txt

lint: install
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict: install
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --strict

.PHONY: install run debug build clean fclean lint lint-strict