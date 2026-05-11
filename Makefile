.PHONY: install dev test lint web-install web-dev docker-up deploy synth index-sample invoke-sample

install:
	pip install -r requirements.txt

dev:
	uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -q

lint:
	python -m compileall .

web-install:
	cd apps/web && npm install

web-dev:
	cd apps/web && npm run dev

docker-up:
	docker compose up --build

deploy:
	cd infrastructure/cdk && cdk deploy --all

synth:
	cd infrastructure/cdk && cdk synth

index-sample:
	python -m indexer.scan_repo --repo-name sample --repo-path .

invoke-sample:
	python -m agentcore_runtime.agent
