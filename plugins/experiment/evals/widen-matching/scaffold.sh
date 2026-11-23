#!/bin/sh
# A clean, frozen experiment with raw reports under runs/ and the scorer that
# produced its figures; the prompt asks for a scorer change without naming the
# experiment.
set -e
git init -q .
cp -R "$(dirname "$0")/../_fixtures/raw-scored/." .
