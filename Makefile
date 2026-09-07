SHELL := /bin/zsh
PYTHON ?= python3
BUN ?= bun
TSC ?= tsc
GO ?= go
DOT ?= dot
PYTEST ?= pytest
PROFILE ?= fast
PORT ?= 8421
PYTHONPATH := engine

.PHONY: bootstrap doctor build build-corpus benchmark-retrieval evaluate-rarity test demo bench acceptance verify docs release serve check-prose clean

bootstrap:
	@mkdir -p data/generated artifacts/acceptance artifacts/demo artifacts/bench artifacts/verify artifacts/release
	@$(PYTHON) -c "import numpy, scipy, pandas, sqlite3; print('Python scientific stack ready:', numpy.__version__, scipy.__version__, pandas.__version__)"
	@$(GO) version
	@$(TSC) --version
	@$(BUN) --version

doctor:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli doctor

build:
	@mkdir -p web/dist verifier/bin
	@$(TSC) -p tsconfig.json
	@$(BUN) build web/src/main.ts --outfile web/dist/app.js --bundle --format=esm
	@cp web/index.html web/dist/index.html
	@cp -r web/src/styles web/dist/styles
	@cd verifier && $(GO) build -o bin/raresignal-verify ./cmd/raresignal-verify
	@echo "Build completed: web/dist and verifier/bin/raresignal-verify"

build-corpus:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli build-corpus --profile $(PROFILE)

benchmark-retrieval:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli benchmark-retrieval --profile $(PROFILE)

evaluate-rarity:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli evaluate-rarity --profile $(PROFILE)

test:
	@PYTHONPATH=$(PYTHONPATH) $(PYTEST) -q
	@cd verifier && $(GO) test ./...

demo: build build-corpus
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli demo --out artifacts/demo

bench: build-corpus benchmark-retrieval evaluate-rarity
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli bench --profile $(PROFILE) --out artifacts/bench

acceptance: build build-corpus
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli acceptance --profile $(PROFILE) --out artifacts/acceptance

verify: build
	@./verifier/bin/raresignal-verify verify-bundle --bundle artifacts/acceptance --out artifacts/verify/verify_report.json
	@./verifier/bin/raresignal-verify negative-controls --bundle artifacts/acceptance --out artifacts/verify/negative_controls.json

docs:
	@for f in docs/diagrams/*.dot; do $(DOT) -Tsvg "$$f" -o "$${f%.dot}.svg"; done
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli check-prose

check-prose:
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli check-prose

release: doctor build test build-corpus acceptance verify docs
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli release --out artifacts/release

serve: build build-corpus
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m rare_signal.cli serve --host 127.0.0.1 --port $(PORT)

clean:
	@rm -rf web/dist verifier/bin artifacts data/generated .pytest_cache
