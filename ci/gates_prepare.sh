#!/usr/bin/env bash
# Fetch People before Org product gates (setup-command for app-lastdb-gates).
set -euo pipefail
bash ci/fetch_people.sh
test -n "${PEOPLE_SHA:-}"
test -n "${PEOPLE_VERSION:-}"
test -d people-source