#!/usr/bin/env bash
# Builds all three services so endorctl can resolve dependencies.
set -euo pipefail
cd "$(dirname "$0")"

echo "==> Java (Maven)"
(cd java-service && mvn -B -q package)

echo "==> Python (pip)"
(cd python-service && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt)

echo "==> Go"
(cd go-service && go build ./...)

echo "All services built."
