#!/bin/sh
set -eu
./node_modules/.bin/esbuild src/main.js --bundle --minify --format=esm --outfile=dist/main.js --legal-comments=linked
