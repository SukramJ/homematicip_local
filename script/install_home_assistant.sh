#!/usr/bin/env bash
# Install the test requirements with another Home Assistant than the pinned one.
#
# Usage: script/install_home_assistant.sh lowest|newest
#   lowest  the version hacs.json promises to support
#   newest  the newest release of the test plugin, betas included
#
# Installs into the active Python environment; meant for CI and throwaway environments.
set -euo pipefail

cd "$(dirname "$0")/.."

case "${1:-}" in
  lowest)
    version=$(python -c 'import json; print(json.load(open("hacs.json"))["homeassistant"])')
    ;;
  newest)
    version=$(python - <<'PY'
import json
from urllib.request import urlopen

from pip._vendor.packaging.version import Version

with urlopen("https://pypi.org/pypi/pytest-homeassistant/json", timeout=30) as response:
    releases = json.load(response)["releases"]
print(max((v for v, files in releases.items() if any(not f["yanked"] for f in files)), key=Version))
PY
)
    ;;
  *)
    echo "Usage: $0 lowest|newest" >&2
    exit 2
    ;;
esac

echo "Home Assistant ${version}"
requirements=$(mktemp -d)
trap 'rm -rf "${requirements}"' EXIT
cp requirements_test_pre_commit.txt "${requirements}/"
# Both follow the version of Home Assistant.
grep -Ev '^(pytest-homeassistant|aiohasupervisor)' requirements_test.txt > "${requirements}/requirements_test.txt"
python -m pip install -r "${requirements}/requirements_test.txt" "pytest-homeassistant[bluetooth]==${version}"
python -m pip install "$(python - <<'PY'
import json
from pathlib import Path

import homeassistant.components

manifest = Path(homeassistant.components.__path__[0], "hassio", "manifest.json")
print(next(r for r in json.loads(manifest.read_text())["requirements"] if r.startswith("aiohasupervisor")))
PY
)"
