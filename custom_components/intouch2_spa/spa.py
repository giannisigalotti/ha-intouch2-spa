"""Connection to the spa through geckolib.

geckolib does all the protocol work. This module follows its connection
events and tells the platforms when the objects it offers change:

- connection objects (status, radio, ping, reconnect...) exist from the start;
- the facade (pumps, lights, heater, registers...) exists while connected.

Commands go through the same geckolib automation objects as the original
``gecko`` integration. Registers read by the declarative table are never
written.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
import logging
from typing import TYPE_CHECKING, Any
import uuid

from geckolib import GeckoAsyncSpaMan, GeckoSpaEvent
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import DISCOVERY_TIMEOUT, DOMAIN, signal_refresh

if TYPE_CHECKING:
    from geckolib import GeckoAsyncFacade
    from geckolib.driver import GeckoStructAccessor
    from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

_REFRESH_EVENTS = (
    GeckoSpaEvent.CLIENT_HAS_STATUS_SENSOR,
    GeckoSpaEvent.CLIENT_HAS_RECONNECT_BUTTON,
    GeckoSpaEvent.CLIENT_HAS_PING_SENSOR,
)


class SpaConnection(GeckoAsyncSpaMan):
    """Keeps the connection to one spa and tells Home Assistant when it changes."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        client_id: str,
        *,
        spa_address: str,
        spa_identifier: str,
        spa_name: str,
        show_ping: bool = False,
        target_range_c: tuple[float | None, float | None] = (None, None),
    ) -> None:
        """Initialize the connection; it starts with ``async with``."""
        super().__init__(
            client_id,
            spa_address=spa_address,
            spa_identifier=spa_identifier,
            spa_name=spa_name,
        )
        self.hass = hass
        self.entry_id = entry_id
        self.show_ping = show_ping
        # Narrower target range chosen in the options (Celsius), see limits.py.
        self.target_range_c = target_range_c
        self.ready = False
        self._ready_task: asyncio.Task | None = None

    async def handle_event(self, event: GeckoSpaEvent, **_kwargs: Any) -> None:
        """Follow geckolib events."""
        if event == GeckoSpaEvent.CLIENT_FACADE_IS_READY:
            self._cancel_ready_task()
            self._ready_task = self.hass.async_create_background_task(
                self._async_facade_ready(), f"{DOMAIN} {self.spa_name} ready"
            )
        elif event == GeckoSpaEvent.CLIENT_FACADE_TEARDOWN:
            self._cancel_ready_task()
            self.ready = False
            _LOGGER.debug("Spa %s no longer available", self.spa_name)
            self.refresh()
        elif event in _REFRESH_EVENTS:
            self.refresh()

    async def _async_facade_ready(self) -> None:
        """Wait for one full update (reminders, WaterCare) like ``gecko`` does."""
        facade = self.facade
        if facade is None:
            return
        await facade.wait_for_one_update()
        self.ready = True
        _LOGGER.debug("Spa %s ready", self.spa_name)
        self.refresh()

    def _cancel_ready_task(self) -> None:
        if self._ready_task is not None and not self._ready_task.done():
            self._ready_task.cancel()
        self._ready_task = None

    def refresh(self) -> None:
        """Ask the platforms to look at the geckolib objects again."""
        async_dispatcher_send(self.hass, signal_refresh(self.entry_id))

    async def async_close(self) -> None:
        """Stop following events and close the connection."""
        self._cancel_ready_task()
        self.ready = False
        await self.async_reset()
        await self.__aexit__(None, None, None)

    @property
    def ready_facade(self) -> GeckoAsyncFacade | None:
        """The facade, only once it has received its first full update."""
        return self.facade if self.ready else None

    @property
    def accessors(self) -> Mapping[str, GeckoStructAccessor]:
        """Registers of the connected spa by name; empty when not connected."""
        facade = self.ready_facade
        return {} if facade is None else facade.spa.accessors

    @property
    def device_info(self) -> DeviceInfo:
        """Device shown in Home Assistant for this spa."""
        # Built in one go: Home Assistant no longer lets a DeviceInfo be
        # changed after it is made.
        details: dict[str, str] = {}
        facade = self.ready_facade
        if facade is not None:
            spa = facade.spa
            details = {
                "model": f"{spa.pack} {spa.version}",
                "sw_version": (
                    f"SpaPack v{spa.revision} Config {spa.config_version} "
                    f"Log {spa.log_version}"
                ),
                "hw_version": (
                    f"EN {spa.intouch_version_en} CO {spa.intouch_version_co}"
                ),
            }
        return DeviceInfo(
            identifiers={(DOMAIN, self.unique_id)},
            name=self.spa_name,
            manufacturer="Gecko Alliance",
            **details,
        )


class _SpaFinder(GeckoAsyncSpaMan):
    """Spa manager used only to discover spas: it ignores the events."""

    async def handle_event(self, event: GeckoSpaEvent, **_kwargs: Any) -> None:
        """Nothing to do: only the descriptors are read."""


async def async_find_spas(address: str) -> list[tuple[str, str]]:
    """Look for spas at an address: list of (identifier, name).

    Only the discovery messages are exchanged: no connection, no writes.
    """
    async with _SpaFinder(str(uuid.uuid4())) as finder:
        await finder.async_set_spa_info(address, None, None)
        try:
            async with asyncio.timeout(DISCOVERY_TIMEOUT):
                await finder.wait_for_descriptors()
        except TimeoutError:
            return []
        return [
            (spa.identifier_as_string, spa.name) for spa in finder.spa_descriptors or []
        ]
