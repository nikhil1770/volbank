.PHONY: venv install lint format run-dashboard daily docker-build docker-up clean

venv:            ## create virtual env
	python -m venv .venv

install:         ## install deps into active env
	pip install --upgrade pip && pip install -r requirements.txt && pip install pre-commit ruff && pre-commit install

lint:            ## check code style
	ruff check .

format:          ## auto-format code
	ruff format . && ruff check --fix .

run-dashboard:   ## launch Streamlit dashboard
	streamlit run dashboard/app.py

daily:           ## run the daily fetch/forecast/VaR cycle
	python scripts/daily_run.py

docker-build:    ## build the image
	docker build -t volbank .

docker-up:       ## run dashboard in a container
	docker compose up --build

clean:           ## remove caches
	find . -type d -name __pycache__ -exec rm -rf {} + ; rm -rf .ipynb_checkpoints
