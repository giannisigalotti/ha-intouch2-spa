"""Config flow, with the spa discovery replaced by a stub."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.intouch2_spa.const import (
    CONF_MAX_TARGET,
    CONF_MIN_TARGET,
    CONF_SHOW_PING,
    CONF_SPA_ADDRESS,
    CONF_SPA_IDENTIFIER,
    CONF_SPA_NAME,
    DOMAIN,
)

from .conftest import SPA_ADDRESS, SPA_ID, SPA_NAME

FIND = "custom_components.intouch2_spa.config_flow.async_find_spas"


async def _start(hass: HomeAssistant) -> str:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    return result["flow_id"]


async def test_one_spa_creates_entry(hass: HomeAssistant) -> None:
    flow_id = await _start(hass)
    with (
        patch(FIND, AsyncMock(return_value=[(SPA_ID, SPA_NAME)])),
        patch("custom_components.intouch2_spa.async_setup_entry", return_value=True),
    ):
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_ADDRESS: f" {SPA_ADDRESS} "}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == SPA_NAME
    assert result["data"][CONF_SPA_ADDRESS] == SPA_ADDRESS
    assert result["data"][CONF_SPA_IDENTIFIER] == SPA_ID
    assert result["data"][CONF_SPA_NAME] == SPA_NAME
    assert result["result"].unique_id == SPA_ID


async def test_invalid_address(hass: HomeAssistant) -> None:
    flow_id = await _start(hass)
    find = AsyncMock()
    with patch(FIND, find):
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_ADDRESS: "spa.local"}
        )
    assert result["errors"] == {CONF_SPA_ADDRESS: "invalid_address"}
    find.assert_not_called()


async def test_no_spa(hass: HomeAssistant) -> None:
    flow_id = await _start(hass)
    with patch(FIND, AsyncMock(return_value=[])):
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_ADDRESS: SPA_ADDRESS}
        )
    assert result["errors"] == {"base": "no_spa"}


async def test_two_spas_ask_which(hass: HomeAssistant) -> None:
    flow_id = await _start(hass)
    other = "SPA66:77:88:99:aa:bb"
    with (
        patch(FIND, AsyncMock(return_value=[(SPA_ID, SPA_NAME), (other, "Other")])),
        patch("custom_components.intouch2_spa.async_setup_entry", return_value=True),
    ):
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_ADDRESS: SPA_ADDRESS}
        )
        assert result["step_id"] == "pick"
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_IDENTIFIER: other}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Other"


async def test_already_configured(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    flow_id = await _start(hass)
    with patch(FIND, AsyncMock(return_value=[(SPA_ID, SPA_NAME)])):
        result = await hass.config_entries.flow.async_configure(
            flow_id, {CONF_SPA_ADDRESS: SPA_ADDRESS}
        )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_options_show_ping(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    with patch("custom_components.intouch2_spa.async_setup_entry", return_value=True):
        result = await hass.config_entries.options.async_init(config_entry.entry_id)
        assert result["type"] is FlowResultType.FORM
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {CONF_SHOW_PING: True}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.options == {CONF_SHOW_PING: True}


async def test_options_target_range(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    config_entry.add_to_hass(hass)
    with patch("custom_components.intouch2_spa.async_setup_entry", return_value=True):
        result = await hass.config_entries.options.async_init(config_entry.entry_id)
        result = await hass.config_entries.options.async_configure(
            result["flow_id"],
            {CONF_SHOW_PING: False, CONF_MIN_TARGET: 38, CONF_MAX_TARGET: 30},
        )
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] == {"base": "invalid_range"}

        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {CONF_SHOW_PING: False, CONF_MAX_TARGET: 38}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert config_entry.options == {CONF_SHOW_PING: False, CONF_MAX_TARGET: 38}
