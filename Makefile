COMPOSE := docker compose -f docker-compose.live.yml
DEVCOMPOSE := docker compose -f docker-compose.dev.yml

dev:
	uvicorn apps.api.main:app --reload --port 8000
up:
	$(COMPOSE) up -d --build
down:
	$(COMPOSE) down
logs:
	$(COMPOSE) logs -f --tail=200
health:
	python scripts/healthcheck.py
seed:
	python scripts/seed_live.py
reset:
	$(COMPOSE) down -v
test:
	pytest -q -p no:cacheprovider
test-integration:
	pytest tests/integration -q -p no:cacheprovider
test-e2e:
	pytest tests/e2e -q -p no:cacheprovider
test-live:
	pytest tests/integration/live -q -p no:cacheprovider
test-live-kafka:
	docker run --rm --network veritas_default -v "$(CURDIR):/v" -w /v -e VERITAS_KAFKA=kafka:9092 -e PIP_ROOT_USER_ACTION=ignore -e PIP_DISABLE_PIP_VERSION_CHECK=1 python:3.12-slim bash -c "pip install -q aiokafka pytest 2>/dev/null; python -u -m pytest tests/integration/live/test_live_kafka.py -q -p no:cacheprovider"
evaluation:
	python scripts/run_eval.py; python scripts/bench_retrieval.py; python scripts/bench_contradiction.py; python scripts/bench_calibration.py
demo:
	python scripts/golden_demo.py
backup:
	python scripts/backup.py backup
