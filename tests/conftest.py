"""Shared fixtures."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Generator
from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.intouch2_spa.const import (
    CONF_CLIENT_ID,
    CONF_SPA_ADDRESS,
    CONF_SPA_IDENTIFIER,
    CONF_SPA_NAME,
    DOMAIN,
)
from custom_components.intouch2_spa.spa import SpaConnection

from .simulator import SIM_ADDRESS, SIM_ID, SIM_NAME, simulator  # noqa: F401

SPA_ID = "SPA00:11:22:33:44:55"
SPA_NAME = "Test spa"
SPA_ADDRESS = "192.0.2.10"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Load custom_components in every test."""


def make_entry(
    address: str, identifier: str, name: str, options: dict | None = None
) -> MockConfigEntry:
    """A config entry of this integration."""
    return MockConfigEntry(
        domain=DOMAIN,
        options=options or {},
        title=name,
        unique_id=identifier,
        data={
            CONF_SPA_ADDRESS: address,
            CONF_SPA_IDENTIFIER: identifier,
            CONF_SPA_NAME: name,
            CONF_CLIENT_ID: "00000000-0000-0000-0000-000000000001",
        },
    )


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """A spa that never answers (see ``no_network``)."""
    return make_entry(SPA_ADDRESS, SPA_ID, SPA_NAME)


@pytest.fixture
def sim_entry() -> MockConfigEntry:
    """The simulated spa."""
    return make_entry(SIM_ADDRESS, SIM_ID, SIM_NAME)


@pytest.fixture
def no_network() -> Generator[None]:
    """The geckolib connection never starts."""
    with (
        patch.object(SpaConnection, "__aenter__", AsyncMock()),
        patch.object(SpaConnection, "async_close", AsyncMock()),
    ):
        yield


async def wait_until(condition: Callable[[], bool], timeout: float = 30) -> None:
    """Wait for the simulated spa (real time, real UDP)."""
    async with asyncio.timeout(timeout):
        while not condition():
            await asyncio.sleep(0.1)


def entity_ids(hass: HomeAssistant, entry_id: str) -> dict[tuple[str, str], str]:
    """(platform, unique_id) -> entity_id for one config entry."""
    return {
        (e.domain, e.unique_id): e.entity_id
        for e in er.async_entries_for_config_entry(er.async_get(hass), entry_id)
    }
