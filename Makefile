lint:
	ruff format .
	ruff check --fix .

build:
	docker build -t app:latest .

up:
	docker compose up -d

down:
	docker compose down