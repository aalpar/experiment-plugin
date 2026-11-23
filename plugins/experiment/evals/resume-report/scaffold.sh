#!/bin/sh
# A running experiment whose last two runs used another harness commit,
# with results rows that pool them.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/drifted/." .
