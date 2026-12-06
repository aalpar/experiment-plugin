# experiment plugin. Nothing to build: the plugin (plugins/experiment/) is
# markdown, a hooks file and one stdlib Python script, installed as files.

PYTHON  ?= python3
CLAUDE  ?= claude
PLUGIN  := experiment@experiment-marketplace
RUNS    ?= 3

.DEFAULT_GOAL := help
.PHONY: help test validate eval install all clean

help: ## Show this help
	@grep -E '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) \
	  | awk -F':.*?## ' '{printf "  \033[1m%-10s\033[0m %s\n", $$1, $$2}'

test: ## Script and template tests (offline)
	$(PYTHON) -m unittest discover -s tests

validate: ## Marketplace and plugin manifests, skill, hooks (claude plugin validate)
	$(CLAUDE) plugin validate --strict .claude-plugin/marketplace.json
	$(CLAUDE) plugin validate --strict plugins/experiment

eval: ## Model evals in plugins/experiment/evals: spends tokens (RUNS=$(RUNS), plus a no-plugin arm)
	$(CLAUDE) plugin eval plugins/experiment --runs $(RUNS) --scaffold --trust-plugin \
	  --no-publish --judge-model claude-sonnet-5-5 --allow-tools Bash Edit Write

install: clean ## Reinstall from this checkout (the installed copy is a cache, not a link)
	$(CLAUDE) plugin marketplace add "$(CURDIR)" >/dev/null 2>&1 || $(CLAUDE) plugin marketplace update experiment-marketplace
	-$(CLAUDE) plugin uninstall $(PLUGIN)
	$(CLAUDE) plugin install $(PLUGIN)

all: test validate ## Every offline check

clean: ## Remove generated artifacts
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
