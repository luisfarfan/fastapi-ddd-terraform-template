.PHONY: install test lint format type-check clean run help

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	poetry install

test: ## Run tests with coverage
	poetry run pytest

test-watch: ## Run tests in watch mode
	poetry run pytest-watch

lint: ## Run linting
	poetry run ruff check .

format: ## Format code with black
	poetry run black .
	poetry run ruff check --fix .

type-check: ## Run type checking
	poetry run mypy src/

clean: ## Clean up generated files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	rm -f .coverage

run: ## Run the application
	poetry run python -m myproject.main

dev: ## Run FastAPI development server with hot reload
	poetry run uvicorn myproject.api.main:app --reload --host 0.0.0.0 --port 8000

serve: ## Run FastAPI production server
	poetry run uvicorn myproject.api.main:app --host 0.0.0.0 --port 8000

db-migrate: ## Create a new migration
	poetry run alembic revision --autogenerate -m "$(msg)"

db-upgrade: ## Apply migrations
	poetry run alembic upgrade head

db-downgrade: ## Rollback one migration
	poetry run alembic downgrade -1

db-reset: ## Reset database (downgrade all and upgrade)
	poetry run alembic downgrade base
	poetry run alembic upgrade head

db-history: ## Show migration history
	poetry run alembic history

db-current: ## Show current migration
	poetry run alembic current

db-init: ## Initialize database with sample data
	poetry run python scripts/init_db.py

db-seed-categories: ## Seed global categories (run once for all users)
	poetry run python scripts/seed_global_categories.py

db-seed-currencies: ## Seed supported currencies (PEN, USD, EUR, etc.)
	poetry run python scripts/seed_currencies.py

db-seed-onboarding: ## Seed onboarding questions (organized in 4 pages)
	poetry run python scripts/seed_onboarding_questions.py

# Infrastructure destruction commands (⚠️ IRREVERSIBLE)
terraform-state-list: ## List all Terraform-managed AWS resources
	cd terraform/environments/dev && terraform state list

terraform-destroy-plan: ## Preview what will be destroyed (dry-run, no changes)
	cd terraform/environments/dev && terraform plan -destroy

terraform-destroy: ## Destroy ALL AWS infrastructure (⚠️ IRREVERSIBLE - deletes EVERYTHING)
	@echo "⚠️  WARNING: This will delete ALL AWS resources!"
	@echo "Including: EC2, RDS, VPC, all data, everything!"
	@echo "Make sure you have backups if needed."
	@read -p "Type 'yes' to continue: " confirm && [ "$$confirm" = "yes" ] || exit 1
	cd terraform/environments/dev && terraform destroy

terraform-destroy-auto: ## Destroy infrastructure without confirmation (⚠️ DANGER - use only if sure)
	cd terraform/environments/dev && terraform destroy -auto-approve

pre-commit: ## Install pre-commit hooks
	poetry run pre-commit install

pre-commit-run: ## Run pre-commit on all files
	poetry run pre-commit run --all-files

all: format lint type-check test ## Run all checks

