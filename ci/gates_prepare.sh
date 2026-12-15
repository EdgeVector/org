#!/usr/bin/env bash
# Fetch People before Org product gates (setup-command for app-lastdb-gates).
set -euo pipefail
# source (not bash): PEOPLE_* exports must stay in this setup shell for the tests below.
# GITHUB_ENV still carries them into the gate command step.
# shellcheck source=ci/fetch_people.sh
source ci/fetch_people.sh
test -n "${PEOPLE_SHA:-}"
test -n "${PEOPLE_VERSION:-}"
test -d people-source
# People 4.x is the Rust CLI at dist/people; App Registry extract is source-only.
if [ -f people-source/scripts/registry-prepare.sh ]; then
  (cd people-source && bash scripts/registry-prepare.sh)
  test -x people-source/dist/people
fi
