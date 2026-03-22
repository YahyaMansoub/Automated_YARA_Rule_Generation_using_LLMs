# Quick Docker Commands for YARA Pipeline

.PHONY: build up down logs shell script clean help

help:
	@echo "YARA Rule Generation Pipeline - Docker Commands"
	@echo ""
	@echo "Usage: make [command]"
	@echo ""
	@echo "Commands:"
	@echo "  make build        - Build Docker image"
	@echo "  make up           - Start Jupyter server"
	@echo "  make down         - Stop & remove container"
	@echo "  make logs         - View container logs"
	@echo "  make shell        - Interactive bash shell"
	@echo "  make script       - Run pipeline directly"
	@echo "  make clean        - Remove images, containers, volumes"
	@echo "  make rebuild      - Clean build from scratch"
	@echo ""

build:
	@echo "Building Docker image..."
	docker-compose build

up:
	@echo "Starting Jupyter notebook server..."
	@echo "Access at: http://localhost:8888"
	@echo ""
	docker-compose up

down:
	@echo "Stopping containers..."
	docker-compose down

logs:
	docker-compose logs -f

shell:
	@echo "Starting interactive bash shell..."
	docker-compose run --rm yara-generator bash

script:
	@echo "Running pipeline directly..."
	docker-compose run --rm yara-generator script

clean:
	@echo "Cleaning up Docker resources..."
	docker-compose down -v
	docker system prune -f

rebuild: clean build
	@echo "Rebuild complete!"

version:
	@echo "Docker version info:"
	docker --version
	docker-compose --version

env-setup:
	@echo "Setting up .env file..."
	@if [ -f ".env" ]; then \
		echo "✓ .env already exists"; \
	else \
		cp .env.example .env; \
		echo "✓ Created .env from .env.example"; \
		echo "  Edit .env and add your GROQ_API_KEY"; \
	fi

.DEFAULT_GOAL := help
