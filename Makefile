PYTHON ?= python3
PORT ?= 8000
PRIVATE_DIR ?= ../sandormehes-private

.PHONY: help setup check test radio portfolio serve serve-public serve-private status

help:
	@echo "make setup  - configure this clone and create private workspace folders"
	@echo "make check  - check Python, whitespace, radio output and static site policies"
	@echo "make test   - verify radio publishing and preview artwork isolation"
	@echo "make radio  - render the radio archive and episode pages"
	@echo "make portfolio - render Home, Music, Instruments, Projects and About"
	@echo "make serve  - preview at http://127.0.0.1:8000 (PORT=8001 to override)"
	@echo "make serve-public - same tracked artwork as make serve"
	@echo "make serve-private - preview the optional private artwork override"
	@echo "make status - show the current branch, tracking, and remotes"

setup:
	$(PYTHON) scripts/dev.py setup --private-dir "$(PRIVATE_DIR)"

check:
	$(PYTHON) scripts/dev.py check
	$(PYTHON) scripts/radio.py check
	$(PYTHON) scripts/portfolio.py check
	$(PYTHON) -m unittest discover -s tests -p test_site.py
	$(PYTHON) -m unittest discover -s tests -p test_portfolio.py

radio:
	$(PYTHON) scripts/radio.py build

portfolio:
	$(PYTHON) scripts/portfolio.py build

serve serve-public: radio portfolio
	$(MAKE) check
	$(PYTHON) scripts/dev.py serve --port $(PORT)

serve-private: radio portfolio
	$(MAKE) check
	$(PYTHON) scripts/dev.py serve --port $(PORT) --private-artwork --private-dir "$(PRIVATE_DIR)"

test:
	$(PYTHON) -m unittest discover -s tests -v

status:
	git status --short --branch
	git branch -vv
	git remote -v
