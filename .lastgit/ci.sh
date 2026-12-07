#!/usr/bin/env bash
# Merge gate for the org app. Run by .github/workflows/ci-required.yml (GitHub Actions).
set -euo pipefail
cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-}"
if [ -z "$PYTHON" ]; then
  if python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    PYTHON="python3"
  else
    for candidate in python3.13 python3.12 python3.11; do
      if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON="$candidate"
        break
      fi
    done
  fi
fi
PYTHON="${PYTHON:-python3}"

# 1. JSON syntax
"$PYTHON" -B -c '
import json, pathlib
for path in ("lastdb-app.json", "app-versioning.json"):
    json.loads(pathlib.Path(path).read_text())
'

# 2. app versioning alignment
"$PYTHON" -B scripts/check-app-versioning.py

# 3. Python syntax
pycache_dir="$(mktemp -d)"
trap 'rm -rf "$pycache_dir"' EXIT
PYTHONPYCACHEPREFIX="$pycache_dir" "$PYTHON" -m py_compile src/org ci/org_launcher.py scripts/check-app-versioning.py

# 4. shell syntax
shopt -s nullglob 2>/dev/null || true
for f in .lastgit/*.sh; do
  [ -f "$f" ] || continue
  echo "bash -n $f"
  bash -n "$f"
done

# 5. venue pin
case "$(head -n 1 .last-stack/pr-venue)" in
  github) : ;;
  *) echo "unrecognized pr-venue: $(head -n 1 .last-stack/pr-venue)" >&2; exit 1 ;;
esac

echo "ci-required: ok"
