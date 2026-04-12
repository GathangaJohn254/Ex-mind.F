.PHONY: help install dev build prod clean logs migrate seed test shell init

help:
	@echo "Available commands:"
	@echo "  make install    - Install dependencies"
	@echo "  make init       - Initialize the project (create .env, setup)"
	@echo "  make dev        - Run development environment"
	@echo "  make build      - Build production images"
	@echo "  make prod       - Run production environment"
	@echo "  make clean      - Clean up containers and volumes"
	@echo "  make logs       - View logs"
	@echo "  make migrate    - Run database migrations"
	@echo "  make seed       - Seed the database"
	@echo "  make test       - Run tests"
	@echo "  make shell      - Open Python shell"

install:
	cd backend && pip install -r requirements/dev.txt
	cd frontend && npm install

init:
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env file"; fi
	@mkdir -p backend/logs backend/uploads backups
	@echo "Project initialized. Update .env with your values."

dev:
	docker-compose -f docker-compose.yml -f docker-compose.override.yml up

build:
	docker-compose -f docker-compose.yml build
	docker-compose -f docker-compose.prod.yml build

prod:
	docker-compose -f docker-compose.prod.yml up -d

clean:
	docker-compose down -v
	docker system prune -f
	rm -rf backend/logs/* backend/uploads/* backups/*

logs:
	docker-compose logs -f

migrate:
	docker-compose exec backend flask db upgrade

seed:
	docker-compose exec backend python scripts/seed_db.py

test:
	docker-compose exec backend pytest
	docker-compose exec frontend npm test

shell:
	docker-compose exec backend python manage.py shell

backup:
	docker-compose exec backend python scripts/backup_db.py

restore:
	docker-compose exec backend python scripts/restore_db.py

health:
	curl -s http://localhost:5000/health | jq .