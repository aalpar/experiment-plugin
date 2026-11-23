#!/bin/sh
# A clean, frozen experiment; the treatment's author offers a hand count that disagrees with the scorer.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/gate-failed/." .
