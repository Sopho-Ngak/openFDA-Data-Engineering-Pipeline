postgres:
	docker compose up -d postgres

airflow-init:
	docker compose up airflow-init

up:
	docker compose up -d

down:
	docker compose down -v

ps:
	docker compose ps

logs-webserver:
	docker compose logs airflow-webserver

logs-scheduler:
	docker compose logs airflow-scheduler


db-shell:
	docker exec -it postgres psql -U postgres -d assignment_db

local-run:
	python3 scripts/orchestrate.py