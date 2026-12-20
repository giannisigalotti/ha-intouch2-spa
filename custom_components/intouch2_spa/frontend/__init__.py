"""Serve the Lovelace card that comes with the integration.

The card is built from ``card/`` in the repository into ``dist/`` here: a
small main file, plus the 3D drawing in a separate file that the browser
fetches only when the drawing is shown. The main file is loaded on every
frontend page, so the card is ready to add without installing anything else.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from ..const import DOMAIN

CARD_DIR = Path(__file__).parent / "dist"
CARD_FILE = CARD_DIR / "intouch2-spa-card.js"
CARD_BASE_URL = f"/{DOMAIN}/card"
CARD_URL = f"{CARD_BASE_URL}/{CARD_FILE.name}"


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and load it in the frontend (once per start)."""
    if hass.http is None or not CARD_FILE.is_file():
        return
    # A hash of the main file in its URL: browsers fetch a new card after an
    # update. The other files have a hash in their own name.
    digest = await hass.async_add_executor_job(_digest)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_BASE_URL, str(CARD_DIR), cache_headers=True)]
    )
    # Without the frontend (e.g. no default_config) nothing loads the card;
    # it can still be added as a dashboard resource by hand.
    if DATA_EXTRA_MODULE_URL in hass.data:
        add_extra_js_url(hass, f"{CARD_URL}?v={digest}")


def _digest() -> str:
    return hashlib.sha256(CARD_FILE.read_bytes()).hexdigest()[:8]
