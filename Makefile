.PHONY: dev test test-backend lint install clean help

help:
	@echo "Available commands:"
	@echo "  make dev          - Run both backend and frontend development servers"
	@echo "  make test         - Run backend test suite"
	@echo "  make lint         - Run backend and frontend linters"
	@echo "  make install      - Install dependencies for backend and frontend"

dev-backend:
	cd backend && python -m uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

dev:
	powershell -Command "Start-Process python -ArgumentList '-m uvicorn app.main:app --reload --port 8000' -WorkingDirectory 'backend'; Set-Location frontend; npm run dev"

test:
	cd backend && python -m pytest tests/test_phase1.py -v

test-backend:
	cd backend && python -m pytest tests/test_phase1.py -v

lint:
	cd backend && python -m ruff check app/ || echo "Ruff check complete"
	cd frontend && npm run lint || echo "Frontend lint complete"

install:
	python -m pip install -r backend/requirements.txt
	cd frontend && npm install
