.PHONY: up down test migrate lint check-secrets install-hooks survey coverage probe-sources

up:
	docker compose up --build

down:
	docker compose down

migrate:
	docker compose run --rm migrate

test:
	python -m pytest

lint:
	python -m ruff check app tests scripts

check-secrets:
	python scripts/check_secrets.py

install-hooks:
	git config core.hooksPath .githooks

survey:
	python -m app.discovery.survey --country all

coverage:
	python -m app.discovery.survey --coverage

probe-sources:
	python -m app.discovery.probe