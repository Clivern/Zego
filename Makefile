uv            ?= uv
npm           ?= npm


help: Makefile
	@echo
	@echo " Choose a command to run in Zego:"
	@echo
	@awk '/^## / { sub(/^## /, ""); i = index($$0, ": "); printf "  %-12s  %s\n", substr($$0, 1, i - 1), substr($$0, i + 2) }' $<
	@echo


## config: Install Python dependencies.
.PHONY: config
config:
	@echo ">> ============= Install Dependencies ============= <<"
	$(uv) sync


## lint: Lint and check the formatting of the Python code.
.PHONY: lint
lint:
	@echo ">> ============= Lint All Files ============= <<"
	$(uv) run ruff check
	$(uv) run ruff format --check


## fmt: Format the Python code.
.PHONY: fmt
fmt:
	@echo ">> ============= Format All Files ============= <<"
	$(uv) run ruff format


## typecheck: Type-check the app with mypy.
.PHONY: typecheck
typecheck:
	@echo ">> ============= Type Check All Files ============= <<"
	$(uv) run mypy


## test: Run the test suite.
.PHONY: test
test:
	@echo ">> ============= Running All Tests ============= <<"
	$(uv) run pytest


## test-unit: Run the unit tests, which need no database or app.
.PHONY: test-unit
test-unit:
	$(uv) run pytest tests/unit


## test-integration: Run the tests that build the app and use the database.
.PHONY: test-integration
test-integration:
	$(uv) run pytest tests/integration


## migrate: Apply pending database migrations.
.PHONY: migrate
migrate:
	@echo ">> ============= Migrate Database ============= <<"
	$(uv) run alembic upgrade head


## migration: Write a migration from model changes, e.g. make migration name="add users".
.PHONY: migration
migration:
	@test -n "$(name)" || (echo 'usage: make migration name="what it does"' && exit 1)
	$(uv) run alembic revision --autogenerate -m "$(name)" \
		--rev-id $$(printf "%04d" $$(( $$(ls app/migrations/versions | grep -c '^[0-9]') + 1 )))
	$(uv) run ruff format app/migrations


## run: Run the API and frontend on port 8000. Build the frontend first with make web-build.
.PHONY: run
run: migrate
	@echo ">> ============= Run Server ============= <<"
	$(uv) run uvicorn app.main:app --host 0.0.0.0 --port 8000


## dev: Run the API with reload on port 8000.
.PHONY: dev
dev: migrate
	@echo ">> ============= Run API With Reload ============= <<"
	$(uv) run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir app


## web-install: Install web dependencies.
.PHONY: web-install
web-install:
	@echo ">> ============= Install Web Dependencies ============= <<"
	cd web && $(npm) install


## web-dev: Run the web dev server on port 3000 (proxies /api to port 8000).
.PHONY: web-dev
web-dev:
	@echo ">> ============= Run Web Dev Server ============= <<"
	cd web && $(npm) run dev


## web-build: Build the web app into web/dist.
.PHONY: web-build
web-build:
	@echo ">> ============= Building Web Assets ============= <<"
	cd web && $(npm) run build


## ci: Run all backend checks.
.PHONY: ci
ci: lint typecheck test
	@echo "\n==> All quality checks passed"


.PHONY: help
