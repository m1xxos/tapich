#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p ../.build/site
./node_modules/.bin/esbuild main.js --bundle --minify --outfile=../.build/site/bundle.js
cp index.html ../models/glb/tapich*.glb ../.build/site/
cp node_modules/three/LICENSE ../.build/site/THREE-LICENSE.txt
