#!/bin/sh
# Run before every push: restart a local server on the working tree, then geometry + console checks.
set -e
cd "$(dirname "$0")/../.."
pkill -f "python3 server.py" || true; (python3 server.py >/tmp/srv.log 2>&1 &); sleep 4
node tools/qa/geom_check.cjs
node tools/qa/console_check.cjs http://localhost:8080
