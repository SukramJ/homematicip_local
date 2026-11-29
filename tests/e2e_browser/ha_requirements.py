"""Print the requirements a real Home Assistant process needs to serve its frontend.

``pytest-homeassistant`` installs Home Assistant's core but not the
requirements of its components, which a real installation always carries. A
process started from that environment needs:

* ``frontend`` (the ``home-assistant-frontend`` wheel) and ``recorder``, which
  the frontend asks for on every load;
* the base components ``get_services`` imports for every page
  (``homeassistant.helpers.service._base_components``): of those, ``ai_task``,
  ``assist_satellite`` and ``camera`` fail to import without their
  requirements, and one failed import fails the command the frontend waits on.

The pins are read from the installed Home Assistant's own manifests, closed
over ``dependencies``, so they follow the Home Assistant version
``requirements_test.txt`` pins instead of a copy here::

    pip install $(python tests/e2e_browser/ha_requirements.py)
"""

from __future__ import annotations

import json
from pathlib import Path

import homeassistant.components

SEEDS = ("frontend", "recorder", "ai_task", "assist_satellite", "camera")


def requirements() -> list[str]:
    """Return the pinned requirements of the seed components and their dependencies."""
    root = Path(homeassistant.components.__file__).parent
    seen: set[str] = set()
    found: set[str] = set()
    todo = list(SEEDS)
    while todo:
        domain = todo.pop()
        if domain in seen:
            continue
        seen.add(domain)
        manifest = json.loads((root / domain / "manifest.json").read_text(encoding="utf-8"))
        found.update(manifest.get("requirements", []))
        todo.extend(manifest.get("dependencies", []))
    return sorted(found)


if __name__ == "__main__":
    print("\n".join(requirements()))
