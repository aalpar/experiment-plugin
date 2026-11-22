# experiment plugin. Nothing to build: the plugin is markdown plus one stdlib
# Python script, installed as files.

PYTHON  ?= python3
CLAUDE  ?= claude
PLUGIN  := experiment@experiment-marketplace

.DEFAULT_GOAL := help
.PHONY: help test validate install all clean

help: ## Show this help
	@grep -E '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) \
	  | awk -F':.*?## ' '{printf "  \033[1m%-10s\033[0m %s\n", $$1, $$2}'

test: ## Script and template tests (offline)
	$(PYTHON) -m unittest discover -s tests

validate: ## Manifests, skill frontmatter and layout (claude plugin validate)
	$(CLAUDE) plugin validate .

install: ## Reinstall from this checkout (the installed copy is a cache, not a link)
	$(CLAUDE) plugin marketplace add "$(CURDIR)" >/dev/null 2>&1 || $(CLAUDE) plugin marketplace update experiment-marketplace
	-$(CLAUDE) plugin uninstall $(PLUGIN)
	$(CLAUDE) plugin install $(PLUGIN)

all: test validate ## Every offline check

clean: ## Remove generated artifacts
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
