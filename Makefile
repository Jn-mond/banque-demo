# Socle de la banque démo - construction et tests (Linux, WSL)
#
#   make            compile tout
#   make test       tests unitaires COBOL, tests Python, Gherkin
#   make lint       contrôle du code Python (ruff)
#   make trace      matrice règles <-> tests
#   make ci         tout ce que lance l'intégration continue
# Avec Visual COBOL, sous Windows : tools/visualcobol.ps1

COBC      ?= cobc
PYTHON    ?= python3
# Dialecte IBM strict, tous les avertissements, contrôles à l'exécution
# (indices, références partielles, données non numériques).
COBFLAGS  ?= -std=ibm-strict -Wall -debug -I src/copy
BUILD     := build
MODULES   := $(patsubst src/cobol/%.cbl,$(BUILD)/%.so,$(wildcard src/cobol/*.cbl))
TESTPGMS  := $(patsubst tests/cobol/%.cbl,$(BUILD)/%,$(wildcard tests/cobol/*.cbl))
# Programmes principaux : compilés pour contrôle. Leurs modules d'accès demandent Db2 (tools/acces.py).
BATCHS    := $(patsubst src/batch/%.cbl,$(BUILD)/%,$(wildcard src/batch/*.cbl))
UTPGMS    := $(filter $(BUILD)/UT%,$(TESTPGMS))

export COB_LIBRARY_PATH := $(CURDIR)/$(BUILD)

.DELETE_ON_ERROR:
.PHONY: all test test-cobol test-python test-gherkin lint trace ci clean

all: $(MODULES) $(TESTPGMS) $(BATCHS)

$(BUILD):
	mkdir -p $(BUILD)

# Un avertissement COBOL fait échouer la construction. Les messages du
# compilateur C sous-jacent sont affichés sans bloquer.
define compiler
@echo "cobc $(1) $<"; $(COBC) $(1) $(COBFLAGS) -o $@ $< 2> $(BUILD)/$*.log; status=$$?; \
cat $(BUILD)/$*.log; \
if [ $$status -ne 0 ] || grep -Eq "^(src|tests)/.*: (warning|error)" $(BUILD)/$*.log; then \
echo "Compilation $* : erreur ou avertissement COBOL"; exit 1; fi
endef

$(BUILD)/%.so: src/cobol/%.cbl src/copy/*.cpy | $(BUILD)
	$(call compiler,-m)

$(BUILD)/%: tests/cobol/%.cbl src/copy/*.cpy | $(BUILD)
	$(call compiler,-x)

$(BUILD)/%: src/batch/%.cbl src/copy/*.cpy | $(BUILD)
	$(call compiler,-x)

test: test-cobol test-python test-gherkin

test-cobol: all
	@echec=0; for p in $(UTPGMS); do $$p || echec=1; done; exit $$echec

test-python: all
	$(PYTHON) -m pytest -q tests/python

test-gherkin: all
	cd specs && $(PYTHON) -m behave --format progress --no-capture

lint:
	$(PYTHON) -m ruff check tools tests specs

trace:
	$(PYTHON) tools/tracabilite.py

ci: lint test trace

clean:
	rm -rf $(BUILD)
