test:
	python -m pytest -v
run:
	python src/pipeline.py data/raw/student-mat.csv
all: test run
