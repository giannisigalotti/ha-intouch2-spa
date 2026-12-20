"""Take over the entities of the ``gecko`` integration for the same spa.

Both integrations give their entities the same unique ids (they come from
geckolib), so each ``gecko`` entity has a twin here. Moving the registry
entries from ``gecko`` to this integration keeps what the user set on them:
entity id, name, icon, area, history. Dashboards and automations keep
working.

The steps:

1. this integration's own entries that have a ``gecko`` twin are removed
   (they were made while both integrations ran side by side);
2. the ``gecko`` entries move here, to this integration's device;
3. the device takes the name and area the user gave to the ``gecko`` one;
4. this integration's other entities (the ones ``gecko`` does not have)
   are renamed after that device name, as new ones will be.

``gecko`` must be disabled (not loaded) first: Home Assistant refuses to move
an entity that is running. Its config entry is left as it is, disabled; the
user can delete it afterwards.
"""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import slugify

from .const import CONF_SPA_IDENTIFIER, DOMAIN

GECKO_DOMAIN = "gecko"
# Key of the spa identifier in a gecko config entry.
GECKO_CONF_SPA_IDENTIFIER = "spaidentifier"


class GeckoStillLoadedError(Exception):
    """The gecko integration is running: it must be disabled first."""


@dataclass
class MigrationResult:
    """What the migration did."""

    moved: int
    removed: int
    renamed: int


def spa_key(entry: ConfigEntry) -> str:
    """Return the spa identifier as used in device identifiers and unique ids."""
    return entry.data[CONF_SPA_IDENTIFIER].replace(":", "")


def find_gecko_entry(hass: HomeAssistant, entry: ConfigEntry) -> ConfigEntry | None:
    """Return the ``gecko`` config entry of the same spa, if there is one."""
    key = spa_key(entry)
    for gecko in hass.config_entries.async_entries(GECKO_DOMAIN):
        ident = gecko.data.get(GECKO_CONF_SPA_IDENTIFIER, "")
        if ident.replace(":", "") == key:
            return gecko
    return None


def gecko_entities(hass: HomeAssistant, gecko: ConfigEntry) -> list[er.RegistryEntry]:
    """Return the registry entries of a ``gecko`` config entry."""
    return er.async_entries_for_config_entry(er.async_get(hass), gecko.entry_id)


async def async_migrate_from_gecko(
    hass: HomeAssistant, entry: ConfigEntry, gecko: ConfigEntry
) -> MigrationResult:
    """Move the ``gecko`` entities of the same spa to ``entry``.

    The caller reloads ``entry`` afterwards.
    """
    if gecko.state is ConfigEntryState.LOADED:
        raise GeckoStillLoadedError
    # Our entities must not be running either while they are removed/renamed.
    if entry.state is ConfigEntryState.LOADED:
        await hass.config_entries.async_unload(entry.entry_id)

    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    key = spa_key(entry)
    device = dev_reg.async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, key)}
    )
    old_device = dev_reg.async_get_device_by_identifier(
        (GECKO_DOMAIN, key), gecko.entry_id
    )

    # 1. our twins of the gecko entities go, and are not remembered (a
    #    removed entity coming back would take its old entity id again)
    theirs = gecko_entities(hass, gecko)
    twins = {(e.domain, e.unique_id) for e in theirs}
    removed = 0
    for own in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if (own.domain, own.unique_id) in twins:
            ent_reg.async_remove(own.entity_id)
            ent_reg.deleted_entities.pop((own.domain, DOMAIN, own.unique_id), None)
            removed += 1

    # 2. the gecko entries move here. Disabling gecko disabled them too: that
    #    is undone, but not a choice the user made on a single entity.
    for theirs_entry in theirs:
        ent_reg.async_update_entity_platform(
            theirs_entry.entity_id,
            DOMAIN,
            new_config_entry_id=entry.entry_id,
            new_device_id=device.id,
        )
        if theirs_entry.disabled_by is er.RegistryEntryDisabler.CONFIG_ENTRY:
            ent_reg.async_update_entity(theirs_entry.entity_id, disabled_by=None)

    # 3. the device keeps the user's name and area
    changes = {}
    if old_device is not None:
        if old_device.name_by_user and not device.name_by_user:
            changes["name_by_user"] = old_device.name_by_user
        if old_device.area_id and not device.area_id:
            changes["area_id"] = old_device.area_id
    if changes:
        device = dev_reg.async_update_device(device.id, **changes) or device

    # 4. our other entities follow the device name, as new ones will
    renamed = 0
    if device.name_by_user:
        old_prefix = f"{slugify(device.name or gecko.title)}_"
        new_prefix = f"{slugify(device.name_by_user)}_"
        for own in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
            if own.platform != DOMAIN or (own.domain, own.unique_id) in twins:
                continue
            object_id = own.entity_id.split(".", 1)[1]
            if old_prefix == new_prefix or not object_id.startswith(old_prefix):
                continue
            new_id = f"{own.domain}.{new_prefix}{object_id[len(old_prefix) :]}"
            if ent_reg.async_is_registered(new_id):
                continue
            ent_reg.async_update_entity(own.entity_id, new_entity_id=new_id)
            renamed += 1

    return MigrationResult(moved=len(theirs), removed=removed, renamed=renamed)
