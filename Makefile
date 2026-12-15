PYTHON ?= python3
PORT ?= 8000
PRIVATE_DIR ?= ../sandormehes-private

.PHONY: help setup check test serve serve-public status

help:
	@echo "make setup  - configure this clone and create private workspace folders"
	@echo "make check  - verify the Python version and check changed-file whitespace"
	@echo "make test   - verify local preview artwork isolation"
	@echo "make serve  - preview at http://127.0.0.1:8000 (PORT=8001 to override)"
	@echo "make serve-public - preview with the published artwork fallback"
	@echo "make status - show the current branch, tracking, and remotes"

setup:
	$(PYTHON) scripts/dev.py setup --private-dir "$(PRIVATE_DIR)"

check:
	$(PYTHON) scripts/dev.py check

serve: check
	$(PYTHON) scripts/dev.py serve --port $(PORT) --private-dir "$(PRIVATE_DIR)"

serve-public: check
	$(PYTHON) scripts/dev.py serve --port $(PORT) --without-private-artwork

test:
	$(PYTHON) -m unittest discover -s tests -v

status:
	git status --short --branch
	git branch -vv
	git remote -v
