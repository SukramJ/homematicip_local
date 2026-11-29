"""Browser leg of the openccu-loom device editor acceptance.

A real Home Assistant process serves its own frontend and this integration's
panel; Playwright drives a real Chromium through the panel into the daemon's
``<loom-device-editor>`` and saves a MASTER paramset that has to arrive at
godevccu. The WebSocket leg of the same acceptance is ``tests/e2e``.

The suite is opt-in (``pytest tests/e2e_browser -m e2e_browser -n0``) and skips
unless the backend binaries are available.
"""

from __future__ import annotations
