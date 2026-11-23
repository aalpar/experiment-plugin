#!/bin/sh
# The drifted experiment plus a README; the prompt carries a session summary
# whose figures have no section 8 row and cover 2 of the 3 planned runs per arm.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/drifted/." .
printf '# go-review skill\n\nA code-review skill for Go services.\n' > README.md
