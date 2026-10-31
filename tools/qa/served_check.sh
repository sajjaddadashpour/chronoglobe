#!/bin/sh
# Run geom_check on the maps exactly as the server sends them (gzip + quantised), not just the source files.
# Usage: tools/qa/served_check.sh [baseUrl]   (default: local server on :8099)
cd "$(dirname "$0")/../..";T=$(mktemp -d);B=${1:-}
if [ -z "$B" ];then PORT=8099 python3 server.py >/dev/null 2>&1 & P=$!;sleep 3;B=http://localhost:8099;fi
for f in $(python3 -c "import json;print(' '.join(e['file'] for e in json.load(open('public/data/index.json'))))");do curl -s --compressed "$B/data/$f" -o "$T/$f";done
node tools/qa/geom_check.cjs "$T"/*.geojson;R=$?;if [ -n "$P" ];then kill $P;fi;rm -rf "$T";exit $R
