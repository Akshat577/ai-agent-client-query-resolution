.PHONY: install run test lint clean docker-up docker-down seed

install:
	pip install -r requirements.txt

run:
	python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

seed:
	python scripts/seed_db.py

test:
	pytest tests/ -v

lint:
	ruff check .

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache data/client_queries.db
