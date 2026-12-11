# Makefile Templates

The complete `Makefile` and `makehelp.sh` for the 2-layer system. `SKILL.md` holds the rules these
templates implement.

## Complete Makefile Template

**Include ALL eight ##@ sections. Adapt commands to the project's toolchain.**

```makefile
# ============================================================================
# Project Makefile
# ============================================================================
# 2-Layer System: This Makefile defines WHAT to do.
# Complex logic (>10 lines, OS branching) goes in makehelp.sh (HOW to do it).
# ============================================================================

.DEFAULT_GOAL := help

# ---------------------------------------------------------------------------
# Variables — adapt to your language/toolchain (see Toolchain Adaptation table)
# ---------------------------------------------------------------------------

# Tools
BUILD_CMD := go build
TEST_CMD := go test
LINT_CMD := golangci-lint run
FMT_CMD := gofmt -w .

# Paths
BINARY_DIR := ./bin
COVERAGE_FILE := coverage.out
DOCS_OUT := ./build/docs

# Derived
VERSION := $(shell git describe --tags 2>/dev/null || echo "0.0.0-dev")

# ---------------------------------------------------------------------------
# Targets
# ---------------------------------------------------------------------------

##@ General

.PHONY: help
help:  ## Display this help message
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} \
		/^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2 } \
		/^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) }' $(MAKEFILE_LIST)

.PHONY: prereqs
prereqs:  ## Check and install prerequisites
	@./makehelp.sh prereqs

##@ Build

.PHONY: all
all: build docs  ## Build everything: binaries and documentation

.PHONY: build
build:  ## Build for local platform (debug mode)
	@$(BUILD_CMD) -o $(BINARY_DIR)/myapp ./cmd/myapp

.PHONY: build-production
build-production:  ## Build optimized production binaries
	@./makehelp.sh build-production $(VERSION)

##@ Test

.PHONY: test
test:  ## Run all tests
	@$(TEST_CMD) ./...

.PHONY: test-unit
test-unit:  ## Run unit tests only (fast, no external deps)
	@$(TEST_CMD) -short ./...

.PHONY: test-integration
test-integration:  ## Run integration tests (requires infrastructure)
	@$(TEST_CMD) -run Integration ./...

##@ Quality

.PHONY: lint
lint:  ## Run linter
	@$(LINT_CMD) ./...

.PHONY: fmt
fmt:  ## Format code
	@$(FMT_CMD)

.PHONY: check
check: lint test docs-check  ## Run lint + test + docs-check together

##@ Docs

.PHONY: docs
docs: docs-api  ## Build all documentation into ./build/docs
	@./makehelp.sh docs

.PHONY: docs-api
docs-api:  ## Generate the API reference from source
	@./makehelp.sh docs-api

.PHONY: docs-check
docs-check:  ## Check docs for change narration and broken links
	@./makehelp.sh docs-check

.PHONY: docs-serve
docs-serve: docs  ## Preview the docs at http://localhost:8000
	@./makehelp.sh docs-serve

.PHONY: docs-run
docs-run: docs-serve  ## Alias for docs-serve

.PHONY: docs-tutorial
docs-tutorial:  ## Launch the tutorial menu in docs/tutorials/ (ARGS="..." to pass arguments)
	@./makehelp.sh docs-tutorial $(ARGS)

##@ Install

.PHONY: install
install: install-dev  ## Alias for install-dev

.PHONY: install-dev
install-dev: build  ## Build and install as symlinks (for development)
	@./makehelp.sh install-dev

.PHONY: install-production
install-production: build-production  ## Build and install as copies (for production)
	@./makehelp.sh install-production

.PHONY: uninstall
uninstall:  ## Remove all installed files
	@./makehelp.sh uninstall

##@ Development

.PHONY: dev
dev: fmt test build  ## Format, test, and build

.PHONY: cycle
cycle: uninstall clean build install  ## Full clean rebuild and install

.PHONY: run
run: build  ## Run <what this software actually does> (ARGS="..." to pass arguments)
	@./makehelp.sh run $(ARGS)

##@ Cleanup

.PHONY: clean
clean:  ## Remove build artifacts and generated docs
	@rm -rf $(BINARY_DIR) $(COVERAGE_FILE) $(DOCS_OUT)

.PHONY: clean-all
clean-all: clean  ## Deep clean including vendor and cache
	@rm -rf vendor
	@$(BUILD_CMD) clean -cache 2>/dev/null || true
```

## Complete makehelp.sh Template

**Every target that delegates to makehelp.sh must have a matching function and dispatcher entry.**

```bash
#!/usr/bin/env bash
set -euo pipefail

# ============================================================================
# makehelp.sh — Complex logic extracted from Makefile
# ============================================================================
# The Makefile defines WHAT; this script implements HOW for anything too
# complex for inline make recipes (>10 lines, OS branching, multi-step ops).
# ============================================================================

BINARY_DIR="./bin"
INSTALL_DIR="${HOME}/.local/bin"
DOCS_DIR="./docs"            # hand-written documentation, never deleted
DOCS_OUT="./build/docs"      # generated output, removed by `make clean`
DOCS_PORT="${DOCS_PORT:-8000}"

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

check_command() {
    if ! command -v "$1" &>/dev/null; then
        echo "Error: $1 is required but not installed" >&2
        return 1
    fi
}

# ---------------------------------------------------------------------------
# Command functions
# ---------------------------------------------------------------------------

cmd_prereqs() {
    echo "Checking prerequisites..."
    case "$(uname -s)" in
        Darwin)
            echo "macOS detected"
            check_command brew || { echo "Install Homebrew first: https://brew.sh" >&2; exit 1; }
            # Adapt: replace with your project's toolchain packages
            brew install go golangci-lint
            ;;
        Linux)
            echo "Linux detected"
            if command -v apt-get &>/dev/null; then
                sudo apt-get update && sudo apt-get install -y golang
            elif command -v dnf &>/dev/null; then
                sudo dnf install -y golang
            fi
            ;;
        *)
            echo "Unsupported OS: $(uname -s)" >&2
            exit 1
            ;;
    esac
    echo "All prerequisites satisfied"
}

cmd_run() {
    # `run` = the most common thing this software does (see the run ladder).
    # Any ARGS the user passed arrive here as "$@" and replace the default invocation.
    local binary="${BINARY_DIR}/myapp"
    if [[ ! -x "$binary" ]]; then
        echo "Error: $binary not found (run 'make build' first)" >&2
        exit 1
    fi
    if [[ $# -gt 0 ]]; then
        exec "$binary" "$@"
    fi
    # Replace with this project's headline invocation — the one the README leads with.
    exec "$binary" serve --port 8080
}

cmd_build_production() {
    local version="${1:-$(git describe --tags 2>/dev/null || echo "0.0.0-dev")}"
    local ldflags="-s -w -X main.Version=${version}"
    local platforms=(
        "darwin/amd64"
        "darwin/arm64"
        "linux/amd64"
        "linux/arm64"
    )

    for platform in "${platforms[@]}"; do
        IFS='/' read -r os arch <<< "$platform"
        output="${BINARY_DIR}/myapp-${os}-${arch}"
        echo "Building ${output}..."
        CGO_ENABLED=0 GOOS=$os GOARCH=$arch go build -ldflags="${ldflags}" -o "$output" ./cmd/myapp
    done
}

cmd_docs_api() {
    # Adapt: this project's API reference generator (see the Toolchain Adaptation table).
    mkdir -p "${DOCS_OUT}/api"
    local pkg
    for pkg in $(go list ./...); do
        go doc -all "$pkg"
    done > "${DOCS_OUT}/api/reference.txt"
    echo "API reference: ${DOCS_OUT}/api/reference.txt"
}

cmd_docs() {
    # Puts the hand-written docs beside the generated API reference, so
    # ${DOCS_OUT} is the complete documentation set that docs-serve previews.
    # Adapt: a project with a site generator builds it here instead
    # (mkdocs build -d "$DOCS_OUT", mdbook build -d "$DOCS_OUT", sphinx-build docs "$DOCS_OUT").
    mkdir -p "$DOCS_OUT"
    if [[ -d "$DOCS_DIR" ]]; then
        cp -R "${DOCS_DIR}/." "${DOCS_OUT}/"
    fi
    echo "Docs built: ${DOCS_OUT}"
}

cmd_docs_check() {
    local targets=() failed=0
    if [[ -d "$DOCS_DIR" ]]; then targets+=("$DOCS_DIR"); fi
    if [[ -f README.md ]]; then targets+=(README.md); fi
    if [[ ${#targets[@]} -eq 0 ]]; then
        echo "docs-check: no ${DOCS_DIR} and no README.md, nothing to check"
        return 0
    fi

    # Change narration ("is now", "no longer", "previously"): doc-guard exits 1 on any hit.
    local guard
    guard="$(command -v doc-guard || true)"
    if [[ -z "$guard" && -x "${HOME}/.claude/hooks/doc-guard" ]]; then
        guard="${HOME}/.claude/hooks/doc-guard"
    fi
    if [[ -n "$guard" ]]; then
        "$guard" scan "${targets[@]}" || failed=1
    else
        echo "docs-check: doc-guard not installed, narration check skipped" >&2
    fi

    # Every relative Markdown link resolves to a file. Fenced code is skipped.
    local file link target
    while IFS= read -r file; do
        while IFS= read -r link; do
            target="${link%%#*}"
            if [[ -z "$target" || "$target" == /* || "$target" =~ ^[a-zA-Z][a-zA-Z0-9+.-]*: ]]; then
                continue
            fi
            if [[ ! -e "$(dirname "$file")/${target}" ]]; then
                echo "${file}: broken link: ${link}" >&2
                failed=1
            fi
        done < <(awk '/^[[:space:]]*```/ { fence = !fence; next } !fence' "$file" \
                 | grep -oE '\]\([^) ]+\)' | sed -E 's/^\]\((.*)\)$/\1/' || true)
    done < <(find "${targets[@]}" -name '*.md' -not -path '*/node_modules/*')

    if [[ "$failed" -ne 0 ]]; then
        echo "docs-check: failed" >&2
        return 1
    fi
    echo "docs-check: ok"
}

cmd_docs_serve() {
    # Adapt: a project with a site generator serves through it (mkdocs serve, mdbook serve).
    check_command python3
    echo "Serving ${DOCS_OUT} at http://localhost:${DOCS_PORT} (Ctrl-C to stop)"
    exec python3 -m http.server "$DOCS_PORT" --directory "$DOCS_OUT"
}

cmd_docs_tutorial() {
    local runner="${DOCS_DIR}/tutorials/run.sh"
    if [[ ! -x "$runner" ]]; then
        echo "Error: no tutorials at ${runner} — build them with the /tutorial skill" >&2
        exit 1
    fi
    exec "$runner" "$@"
}

cmd_install_dev() {
    # install-dev creates SYMLINKS so rebuilds work without reinstalling
    mkdir -p "$INSTALL_DIR"
    local binary="${BINARY_DIR}/myapp"
    ln -sf "$(pwd)/${binary}" "${INSTALL_DIR}/myapp"
    echo "Installed: ${INSTALL_DIR}/myapp -> $(pwd)/${binary} (symlink)"
}

cmd_install_production() {
    # install-production COPIES binaries (self-contained, works after source removal)
    mkdir -p "$INSTALL_DIR"
    local os arch binary
    os="$(uname -s | tr '[:upper:]' '[:lower:]')"
    arch="$(uname -m)"
    [[ "$arch" == "x86_64" ]] && arch="amd64"
    [[ "$arch" == "aarch64" ]] && arch="arm64"
    binary="${BINARY_DIR}/myapp-${os}-${arch}"

    cp -f "$binary" "${INSTALL_DIR}/myapp"
    chmod +x "${INSTALL_DIR}/myapp"
    echo "Installed: ${INSTALL_DIR}/myapp (copy)"
}

cmd_uninstall() {
    rm -f "${INSTALL_DIR}/myapp"
    echo "Uninstalled: ${INSTALL_DIR}/myapp"
}

# ---------------------------------------------------------------------------
# Dispatcher — one entry per makehelp.sh-delegated target
# ---------------------------------------------------------------------------

case "${1:-}" in
    prereqs)            cmd_prereqs ;;
    run)                shift; cmd_run "$@" ;;
    build-production)   cmd_build_production "${2:-}" ;;
    docs)               cmd_docs ;;
    docs-api)           cmd_docs_api ;;
    docs-check)         cmd_docs_check ;;
    docs-serve)         cmd_docs_serve ;;
    docs-tutorial)      shift; cmd_docs_tutorial "$@" ;;
    install-dev)        cmd_install_dev ;;
    install-production) cmd_install_production ;;
    uninstall)          cmd_uninstall ;;
    *)
        echo "Usage: $0 {prereqs|run|build-production|docs|docs-api|docs-check|docs-serve|docs-tutorial|install-dev|install-production|uninstall}" >&2
        exit 1
        ;;
esac
```
