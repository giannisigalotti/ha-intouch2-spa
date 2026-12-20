"""The integration serves its dashboard card."""

from __future__ import annotations

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, UrlManager
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.intouch2_spa.const import DOMAIN
from custom_components.intouch2_spa.frontend import (
    CARD_BASE_URL,
    CARD_DIR,
    CARD_FILE,
    CARD_URL,
)


async def test_card_is_served_and_loaded(
    hass: HomeAssistant, hass_client: ClientSessionGenerator
) -> None:
    # The real frontend needs its web files; only its list of extra modules
    # matters here.
    hass.data[DATA_EXTRA_MODULE_URL] = UrlManager(lambda *_: None, [])
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()

    urls = hass.data[DATA_EXTRA_MODULE_URL].urls
    assert any(url.startswith(f"{CARD_URL}?v=") for url in urls)

    client = await hass_client()
    response = await client.get(CARD_URL)
    assert response.status == 200
    assert await response.read() == CARD_FILE.read_bytes()
    # The 3D drawing, loaded on demand from the same folder.
    for chunk in CARD_DIR.glob("chunk-*.js"):
        assert (await client.get(f"{CARD_BASE_URL}/{chunk.name}")).status == 200


async def test_without_the_frontend_the_card_is_still_served(
    hass: HomeAssistant, hass_client: ClientSessionGenerator
) -> None:
    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_client()
    assert (await client.get(CARD_URL)).status == 200


def test_card_is_built() -> None:
    """The built card is in the integration; three.js is in a separate file."""
    main = CARD_FILE.read_bytes()
    assert b'customElements.define("intouch2-spa-card"' in main
    assert len(main) < 100_000
    assert any(b"WebGLRenderer" in f.read_bytes() for f in CARD_DIR.glob("chunk-*.js"))
