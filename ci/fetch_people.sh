#!/usr/bin/env bash
# Fetch People from the PROD App Registry (same logic as EdgeVector/.github app-dependency).
set -euo pipefail

readonly GITHUB_ACTIONS_SHA=8f54c28453e3ae2297e7ede874a168ef0c3d68cc
root="$RUNNER_TEMP/edgevector-github"
if [ ! -d "$root/.git" ]; then
  env -u GH_TOKEN -u GITHUB_TOKEN git clone --filter=blob:none \
    https://github.com/EdgeVector/.github.git "$root"
fi
git -C "$root" fetch --depth 1 origin "$GITHUB_ACTIONS_SHA"
git -C "$root" checkout --detach "$GITHUB_ACTIONS_SHA"

bash "$root/lastdb_contract/install.sh"

contract_venv="${RUNNER_TEMP}/lastdb-contract-venv"
py="$contract_venv/bin/python3"
test -x "$py"
export PATH="$contract_venv/bin:$PATH"

out="$RUNNER_TEMP/people-fetch.out"
: >"$out"
GITHUB_OUTPUT="$out" "$py" "$root/app-dependency/fetch.py" \
  --app-id people \
  --path people-source \
  --channel next \
  --api-version 5

while IFS= read -r line; do
  [[ "$line" == *=* ]] || continue
  echo "$line" >>"${GITHUB_ENV:?}"
done <"$out"
