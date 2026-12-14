PYTHON ?= python3
PORT ?= 8000

.PHONY: help setup check serve status

help:
	@echo "make setup  - configure this clone and create private workspace folders"
	@echo "make check  - verify the Python version and check changed-file whitespace"
	@echo "make serve  - preview at http://127.0.0.1:8000 (PORT=8001 to override)"
	@echo "make status - show the current branch, tracking, and remotes"

setup:
	$(PYTHON) scripts/dev.py setup

check:
	$(PYTHON) scripts/dev.py check

serve: check
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory .

status:
	git status --short --branch
	git branch -vv
	git remote -v
