.PHONY: venv install migrate run

venv:
	python3 -m venv .venv

install:
	. .venv/bin/activate && pip install -r requirements.txt

migrate:
	. .venv/bin/activate && python manage.py migrate

run:
	. .venv/bin/activate && python manage.py runserver 0.0.0.0:8000

