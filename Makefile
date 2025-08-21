# Commandes build/migrate/test
# Makefile pour pipeline ETL -> Neo4j (local, Neo4j Desktop)
# Usage:
#   make install    # crée .venv et installe dépendances
#   make extract    # exécute 01_extract.py
#   make transform  # exécute 02_transform_clean.py
#   make dedupe     # exécute 03_dedupe_match.py
#   make relations  # exécute 04_build_relations.py
#   make export     # exécute 05_export_csv.py
#   make load       # exécute 06_load_neo4j.py
#   make run        # exécute tout dans l'ordre
#   make clean      # supprime fichiers intermédiaires

VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

SCRIPTS := migration/scripts
OUTPUT_DIR := migration/output

# Packages minimum requis (ajoute ou retire selon besoin)
REQS := python-dotenv psycopg2-binary pandas sqlalchemy neo4j rapidfuzz python-dateutil tqdm

.PHONY: help install venv extract transform dedupe relations export load run clean

help:
	@echo "Makefile pour pipeline ETL -> Neo4j"
	@echo ""
	@echo "Targets disponibles :"
	@echo "  make install    -> crée .venv et installe dépendances"
	@echo "  make extract    -> exécute 01_extract.py"
	@echo "  make transform  -> exécute 02_transform_clean.py"
	@echo "  make dedupe     -> exécute 03_dedupe_match.py"
	@echo "  make relations  -> exécute 04_build_relations.py"
	@echo "  make export     -> exécute 05_export_csv.py"
	@echo "  make load       -> exécute 06_load_neo4j.py"
	@echo "  make run        -> exécute toutes les étapes ci-dessus dans l'ordre"
	@echo "  make clean      -> supprime les fichiers intermédiaires dans migration/output"

# créer venv si introuvable
venv:
	@test -d $(VENV) || python3 -m venv $(VENV)
	@$(PIP) install --upgrade pip
	@echo "✅ Virtualenv prêt dans $(VENV)"

# installe les dépendances dans le venv
install: venv
	@if [ ! -f .env ]; then echo ".env non trouvé — crée un fichier .env avant d'installer."; exit 1; fi
	@echo "📦 Installation des dépendances..."
	@$(PIP) install $(REQS)
	@echo "✅ Dépendances installées."

# chaque étape exécute le script correspondant
extract:
	@mkdir -p $(OUTPUT_DIR)
	@echo "📥 Extraction depuis PostgreSQL..."
	@$(PYTHON) $(SCRIPTS)/01_extract.py

transform:
	@echo "🧼 Nettoyage et normalisation..."
	@$(PYTHON) $(SCRIPTS)/02_transform_clean.py

dedupe:
	@echo "🔎 Déduplication / création canonical_id..."
	@$(PYTHON) $(SCRIPTS)/03_dedupe_match.py

relations:
	@echo "🔗 Déduction des relations père/mère..."
	@$(PYTHON) $(SCRIPTS)/04_build_relations.py

export:
	@echo "🗄 Export CSV pour Neo4j..."
	@$(PYTHON) $(SCRIPTS)/05_export_csv.py

load:
	@echo "🚚 Chargement dans Neo4j..."
	@$(PYTHON) $(SCRIPTS)/06_load_neo4j.py

# pipeline complet
run: install extract transform dedupe relations export load
	@echo "🎉 Pipeline terminé."

# nettoyage des fichiers intermédiaires
clean:
	@echo "🧹 Nettoyage des fichiers intermédiaires..."
	@rm -f $(OUTPUT_DIR)/*.parquet $(OUTPUT_DIR)/*.csv || true
	@echo "✅ Clean done."