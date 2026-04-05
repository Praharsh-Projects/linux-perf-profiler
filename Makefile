PYTHON ?= python

.PHONY: build profile parse report baseline test clean

build:
	./scripts/build_workloads.sh

profile:
	./scripts/run_perf.sh

parse:
	$(PYTHON) -m profiler.parse_perf --input-dir reports/raw --output-csv reports/parsed_metrics.csv --output-json reports/parsed_metrics.json

report:
	$(PYTHON) -m profiler.report --raw-dir reports/raw --baseline baselines/baseline.json --output reports/latest_report.md

baseline:
	$(PYTHON) -c "from profiler.parse_perf import parse_directory; from profiler.regression import save_baseline; df=parse_directory('reports/raw'); save_baseline(df, 'baselines/baseline.json'); print('Baseline saved')"

test:
	PYTHONPATH=. pytest -q

clean:
	rm -rf workloads/bin reports/raw reports/figures/*.png reports/latest_report.md reports/parsed_metrics.csv reports/parsed_metrics.json
