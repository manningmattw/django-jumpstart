PYTHON ?= python3
PROJECT ?=
APP ?=
SKIP_LOCAL_INSTALL ?=

.PHONY: help setup init install _install-if-venv env up down logs shell db-shell migrate createsuperuser

help: ## Show available make commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

setup: init _install-if-venv up migrate createsuperuser ## Full automatic setup for a new project
	@echo ""
	@echo "Setup complete! Your Django app is running at http://localhost:8000"
	@echo "Admin interface: http://localhost:8000/admin"

init: ## Rename project/app references, directories, and generate .env (PROJECT=... APP=...)
	$(PYTHON) django_jumpstart.py setup $(if $(PROJECT),--project "$(PROJECT)") $(if $(APP),--app "$(APP)")

install: ## Install project and dev dependencies locally from pyproject.toml
	$(PYTHON) -m pip install -e ".[dev]"

_install-if-venv:
	@if [ -n "$(SKIP_LOCAL_INSTALL)" ]; then \
		echo "Skipping local virtualenv install (SKIP_LOCAL_INSTALL is set)."; \
	elif $(PYTHON) -c "import sys; sys.exit(0 if sys.prefix != sys.base_prefix else 1)"; then \
		echo "Active virtual environment detected; installing dependencies locally..."; \
		$(PYTHON) -m pip install -e ".[dev]"; \
	else \
		echo "No active local virtual environment detected; skipping local pip install (Docker handles container dependencies)."; \
		echo "Tip: activate a virtualenv and run 'make install' if you want local IDE tooling."; \
	fi

env: ## Generate .env with a Django SECRET_KEY
	$(PYTHON) django_jumpstart.py

up: ## Build and start Docker development containers
	docker compose up -d --build --force-recreate

down: ## Stop and remove Docker containers
	docker compose down

logs: ## Follow Docker container logs
	docker compose logs -f

shell: ## Open an interactive bash shell in the app container
	docker compose exec -it app bash

db-shell: ## Open an interactive bash shell in the Postgres container
	docker compose exec -it db bash

migrate: ## Wait for Postgres and run Django migrations in the app container
	@echo "Waiting for Postgres to be ready..."
	@for i in $$(seq 1 30); do \
		if docker compose exec -T db pg_isready -U postgres >/dev/null 2>&1; then \
			break; \
		fi; \
		if [ $$i -eq 30 ]; then \
			echo "Error: Postgres did not become ready in time."; \
			exit 1; \
		fi; \
		sleep 1; \
	done
	docker compose up -d app
	docker compose exec app python manage.py migrate

createsuperuser: ## Create a Django superuser account in the app container
	docker compose exec app python manage.py createsuperuser
