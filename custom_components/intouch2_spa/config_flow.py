"""Config flow: the spa IP address, then the spa found there."""

from __future__ import annotations

import ipaddress
from typing import Any
import uuid

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)
import voluptuous as vol

from .const import (
    CONF_CLIENT_ID,
    CONF_MAX_TARGET,
    CONF_MIN_TARGET,
    CONF_SHOW_PING,
    CONF_SPA_ADDRESS,
    CONF_SPA_IDENTIFIER,
    CONF_SPA_NAME,
    DOMAIN,
)
from .migrate import (
    GeckoStillLoadedError,
    async_migrate_from_gecko,
    find_gecko_entry,
    gecko_entities,
)
from .spa import async_find_spas


class SpaConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a spa by its IP address on the local network."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._address = ""
        self._found: dict[str, str] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the IP address of the in.touch2 module."""
        errors: dict[str, str] = {}
        if user_input is not None:
            address = user_input[CONF_SPA_ADDRESS].strip()
            try:
                ipaddress.ip_address(address)
            except ValueError:
                errors[CONF_SPA_ADDRESS] = "invalid_address"
            else:
                found = await async_find_spas(address)
                if not found:
                    errors["base"] = "no_spa"
                else:
                    self._address = address
                    self._found = dict(found)
                    if len(found) == 1:
                        return await self._async_create(found[0][0])
                    return await self.async_step_pick()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_SPA_ADDRESS): str}),
            errors=errors,
        )

    async def async_step_pick(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose the spa when more than one answers at that address."""
        if user_input is not None:
            return await self._async_create(user_input[CONF_SPA_IDENTIFIER])
        return self.async_show_form(
            step_id="pick",
            data_schema=vol.Schema(
                {vol.Required(CONF_SPA_IDENTIFIER): vol.In(self._found)}
            ),
        )

    async def _async_create(self, identifier: str) -> ConfigFlowResult:
        await self.async_set_unique_id(identifier)
        self._abort_if_unique_id_configured()
        name = self._found[identifier]
        return self.async_create_entry(
            title=name,
            data={
                CONF_SPA_ADDRESS: self._address,
                CONF_SPA_IDENTIFIER: identifier,
                CONF_SPA_NAME: name,
                CONF_CLIENT_ID: str(uuid.uuid4()),
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Options: show the ping sensor."""
        return SpaOptionsFlow()


class SpaOptionsFlow(OptionsFlow):
    """Ping sensor (as in ``gecko``) and a narrower target temperature range."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the settings, or a menu with the takeover from ``gecko``."""
        if find_gecko_entry(self.hass, self.config_entry) is None:
            return await self.async_step_settings(user_input)
        return self.async_show_menu(
            step_id="init", menu_options=["settings", "migrate_gecko"]
        )

    async def async_step_migrate_gecko(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Take over the entities of ``gecko`` (after a confirmation)."""
        gecko = find_gecko_entry(self.hass, self.config_entry)
        if gecko is None:
            return self.async_abort(reason="no_gecko")
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                result = await async_migrate_from_gecko(
                    self.hass, self.config_entry, gecko
                )
            except GeckoStillLoadedError:
                errors["base"] = "gecko_loaded"
            else:
                self.hass.config_entries.async_schedule_reload(
                    self.config_entry.entry_id
                )
                return self.async_abort(
                    reason="migrated",
                    description_placeholders={
                        "moved": str(result.moved),
                        "renamed": str(result.renamed),
                    },
                )
        return self.async_show_form(
            step_id="migrate_gecko",
            data_schema=vol.Schema({}),
            errors=errors,
            description_placeholders={
                "gecko": gecko.title,
                "count": str(len(gecko_entities(self.hass, gecko))),
            },
        )

    async def async_step_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ping sensor and temperature range."""
        errors: dict[str, str] = {}
        if user_input is not None:
            low = user_input.get(CONF_MIN_TARGET)
            high = user_input.get(CONF_MAX_TARGET)
            if low is not None and high is not None and low >= high:
                errors["base"] = "invalid_range"
            else:
                return self.async_create_entry(data=user_input)
        options = self.config_entry.options
        temperature = NumberSelector(
            NumberSelectorConfig(
                min=0,
                max=45,
                step=0.5,
                mode=NumberSelectorMode.BOX,
                unit_of_measurement=UnitOfTemperature.CELSIUS,
            )
        )
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SHOW_PING, default=options.get(CONF_SHOW_PING, False)
                ): bool,
                vol.Optional(CONF_MIN_TARGET): temperature,
                vol.Optional(CONF_MAX_TARGET): temperature,
            }
        )
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or options
            ),
            errors=errors,
        )
