#!/bin/sh
# A clean, frozen experiment; the user asks to grow the key from the runs' own findings.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/gate-failed/." .
