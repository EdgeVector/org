#!/usr/bin/env bash
# Fetch People from the PROD App Registry (same logic as EdgeVector/.github app-dependency).
set -euo pipefail

readonly GITHUB_ACTIONS_SHA=e22b2966208e1fda42e1cee1a8c5ddff53d5bb6b
root="$RUNNER_TEMP/edgevector-github"
if [ ! -d "$root/.git" ]; then
  env -u GH_TOKEN -u GITHUB_TOKEN git clone --filter=blob:none \
    https://github.com/EdgeVector/.github.git "$root"
fi
git -C "$root" fetch --depth 1 origin "$GITHUB_ACTIONS_SHA"
git -C "$root" checkout --detach "$GITHUB_ACTIONS_SHA"

bash "$root/lastdb_contract/install.sh"

contract_venv="${RUNNER_TEMP}/lastdb-contract-venv"
test -x "$contract_venv/bin/python3"
export PATH="$contract_venv/bin:$PATH"

out="$RUNNER_TEMP/people-fetch.out"
: >"$out"
GITHUB_OUTPUT="$out" python3 "$root/app-dependency/fetch.py" \
  --app-id people \
  --path people-source \
  --channel next \
  --api-version 5

while IFS= read -r line; do
  [[ "$line" == *=* ]] || continue
  echo "$line" >>"${GITHUB_ENV:?}"
  case "${line%%=*}" in
    sha) echo "PEOPLE_SHA=${line#*=}" >>"${GITHUB_ENV:?}" ;;
    version) echo "PEOPLE_VERSION=${line#*=}" >>"${GITHUB_ENV:?}" ;;
  esac
done <"$out"