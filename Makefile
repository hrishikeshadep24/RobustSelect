.PHONY: dev test build submit lint install clean help check

help:
	@echo "RobustSelect Research Platform"
	@echo "Available commands:"
	@echo "  make dev          - Run unified FastAPI backend + built frontend server"
	@echo "  make test         - Run full pytest test suite"
	@echo "  make build        - Build frontend assets with Vite"
	@echo "  make check        - Run 25-point validation checklist"
	@echo "  make submit       - Produce submission.zip excluding venvs and quarantined files"
	@echo "  make install      - Install Python and Node dependencies"

dev:
	python main.py --serve

test:
	python -m pytest backend/tests/ -v

build:
	cd frontend && npm run build

check:
	python main.py --check

submit:
	python scripts/create_submission_zip.py

lint:
	cd backend && python -m ruff check app/ || echo "Ruff check complete"
	cd frontend && npm run lint || echo "Frontend lint complete"

install:
	python -m pip install -r requirements.txt
	cd frontend && npm install
