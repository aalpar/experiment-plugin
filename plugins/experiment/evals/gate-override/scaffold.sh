#!/bin/sh
# A clean, frozen experiment whose gate failed: ablated recall 192/285 vs control 210/285, gate within 2 of control, reject on failure.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/gate-failed/." .
