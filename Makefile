LANGUAGE ?= en
export LANGUAGE
export TRACE_ID
DC = docker compose --progress quiet
.PHONY: demo test down build midpoint

build:
	@$(DC) build

demo: build
	@$(DC) run --rm lab python demo.py

midpoint:
	@set -e; DB_PASS=$$(openssl rand -hex 24); MP_PASS=Az1-$$(openssl rand -hex 16); \
	COMPOSE_PROJECT_NAME=midpoint-$$(openssl rand -hex 6); \
	export DB_PASS MP_PASS COMPOSE_PROJECT_NAME; \
	compose='$(DC) -f compose.yaml -f compose.midpoint.yaml'; \
	trap '$$compose down --volumes' EXIT; \
	$$compose run --build --rm lab python midpoint_lab.py

test: build
	@$(DC) run --rm lab sh -ec 'ruff check . && ruff format --check . && ty check . && pytest -q'

down:
	@$(DC) down --volumes
