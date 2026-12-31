"""Device icon proxy for the Homematic configuration panel."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Final

from aiohttp import ClientError, ClientResponse, ClientTimeout, web

from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client
from homeassistant.helpers.http import HomeAssistantView
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN

if TYPE_CHECKING:
    from .control_unit import ControlUnit

_CCU_IMAGE_PATH: Final = "/config/img/devices/250"

# Only allow safe filenames: word chars, hyphens, dots — no path traversal
_SAFE_FILENAME_RE: Final = re.compile(r"^[\w\-.]+\.png$")

_PNG_SIGNATURE: Final = b"\x89PNG\r\n\x1a\n"
# Assumption: a device picture of 250 pixels stays far below this.
_MAX_ICON_BYTES: Final = 1024 * 1024
_ICON_TIMEOUT: Final = ClientTimeout(total=10)
_CHUNK_SIZE: Final = 64 * 1024

ICON_VIEW_REGISTERED_KEY: HassKey[bool] = HassKey("homematicip_local_icon_view_registered")


async def _read_png(*, response: ClientResponse) -> bytes | None:
    """Return the body of the response when it is a PNG of acceptable size, else None."""
    data = bytearray()
    async for chunk in response.content.iter_chunked(_CHUNK_SIZE):
        data += chunk
        if len(data) > _MAX_ICON_BYTES:
            return None
    return bytes(data) if data.startswith(_PNG_SIGNATURE) else None


class DeviceIconView(HomeAssistantView):
    """
    Proxy device icon images from the CCU.

    The view needs no authentication, because an image tag cannot send one. It
    therefore passes on nothing but a PNG, always declared as one.
    """

    url = "/api/homematicip_local/{entry_id}/device_icon/{filename}"
    name = "api:homematicip_local:device_icon"
    requires_auth = False

    async def get(
        self,
        request: web.Request,
        entry_id: str,
        filename: str,
    ) -> web.Response:
        """Proxy a device icon image from the CCU."""
        if not _SAFE_FILENAME_RE.match(filename):
            raise web.HTTPNotFound

        hass: HomeAssistant = request.app["hass"]

        if (entry := hass.config_entries.async_get_entry(entry_id)) is None or entry.domain != DOMAIN:
            raise web.HTTPNotFound

        if not hasattr(entry, "runtime_data"):
            raise web.HTTPNotFound

        control: ControlUnit = entry.runtime_data
        base_url = control.central.config.create_central_url()
        ccu_url = f"{base_url}{_CCU_IMAGE_PATH}/{filename}"

        # Reuse the same client session that was passed to aiohomematic
        session = aiohttp_client.async_get_clientsession(hass)

        try:
            async with session.get(
                ccu_url, ssl=control.central.config.verify_tls, allow_redirects=False, timeout=_ICON_TIMEOUT
            ) as resp:
                data = await _read_png(response=resp) if resp.status == 200 else None
        except (ClientError, TimeoutError) as err:
            raise web.HTTPNotFound from err
        if data is None:
            raise web.HTTPNotFound
        return web.Response(
            body=data,
            content_type="image/png",
            headers={
                "Cache-Control": "public, max-age=86400",
                "Content-Security-Policy": "default-src 'none'; sandbox",
            },
        )
