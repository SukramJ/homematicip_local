# Resilience audit profile

What a resilience audit of this integration starts from. It is the input of the
owner's `resilience-audit` method, which several repositories share and which
is kept outside this one. The page describes structure, promises and decisions.
It never names an open finding.

The integration has no process of its own: it runs inside Home Assistant. Its
"restart" is a reload of the config entry, its "installation" is the config
entry with the registries and its files. It reaches a CCU directly through
aiohomematic, or through the daemon openccu-loom with openccu-loom-client. What
aiohomematic keeps and promises stands in the profile of that repository, the
panel and the cards in the one of the frontend repository.

## What a user would lose

1. **The identity of entities and devices.** A changed `unique_id`, a changed
   device identifier or a removed registry entry costs the `entity_id`, the
   history, areas, automations, dashboards and the user's own names.
2. **The config entry**: address, credentials or token, interfaces and the
   advanced settings, among them the list of un-ignored parameters.
3. **Home Assistant itself**, if a setup, an unload or a handler blocks it.
4. **Control and truth after an outage**: entities that stay unavailable or show
   an old value as current, until someone reloads the entry.
5. **Automations**, if an event, an action or an attribute changes its form.
6. **Backups of the CCU** below the configuration folder.
7. **Helper values**: what the user set in action selects and numbers, the
   content of a text display, the history of configuration changes.

## State

| State                                | Where it is kept                                                     | Written when                                                | Can it be recreated          | Version mark                     | Code                                                       |
| ------------------------------------ | -------------------------------------------------------------------- | ----------------------------------------------------------- | ---------------------------- | -------------------------------- | ---------------------------------------------------------- |
| Config entry                         | Home Assistant                                                       | setup flow, options, re-authentication, switch of the backend | by hand                      | 18, minor 2                      | `ENTRY_VERSION` in `const.py`, `async_migrate_entry`       |
| `unique_id` of the entry             | Home Assistant                                                       | setup flow; when the serial of the CCU changes              | from the CCU                 | none                             | `_async_reanchor_hub_unique_ids_on_serial_change`, `loom_serial.py` |
| `unique_id` of entities              | entity registry                                                      | when added; rewritten by the migrations at each setup       | no                           | none, recognised by their form   | `generic_entity.py`, `event.py`, `button.py`, `_async_migrate_*` in `__init__.py` |
| Device identifiers, child devices    | device registry                                                      | when added; rewritten by the migration at each setup        | no, areas and names are lost | none                             | `support.get_device_identifier`, `_async_migrate_device_identifiers` |
| Values of action numbers             | `.storage/homematicip_local.action_number.<entry_id>`                | at each change                                              | no                           | 1                                | `ActionNumberStore` in `number.py`                         |
| Values of action selects             | `.storage/homematicip_local.action_select.<entry_id>`                | at each change                                              | no                           | 1                                | `ActionSelectStore` in `select.py`                         |
| Content of a text display            | one `.storage` file per display, named after its `unique_id`         | after each command                                          | no                           | 1                                | `TextDisplayStore` in `notify.py`                          |
| History of configuration changes     | `.storage/homematicip_local.config_changes`, shared by all entries   | after each saved change                                     | no                           | 1, minor 2                       | `_HistoryStore` in `websocket_api.py`                      |
| Last states                          | Home Assistant's restore state                                       | by Home Assistant                                           | from the CCU                 | -                                | `AioHomematicGenericRestoreEntity`, `RestoreSensor`, `RestoreNumber` |
| Backups of the CCU and their records | `<config>/homematicip_local/<backup path>`, `*.sbk`, `*_meta.json`   | backup of Home Assistant, button, action                    | no                           | none                             | `backup.py`, `backup_files.py`                             |
| Caches, incidents, recordings        | `<config>/homematicip_local/cache`, `session`                        | by aiohomematic                                             | see there                    | see there                        | aiohomematic                                               |
| Repair issues                        | issue registry                                                       | by events of the central                                    | raised again if still true   | none                             | `control_unit.py`, `_cleanup_stale_issues`                 |
| Editing sessions of the panel        | memory only                                                          | -                                                           | no                           | -                                | `_get_sessions` in `websocket_api.py`                      |
| Confirmation of a new device         | memory only                                                          | -                                                           | not stated                   | -                                | `REPAIR_CALLBACKS` in `repairs.py`                         |

## Supported upgrades

Of the integration:

| From | To | Way back | Where it is promised |
| --- | --- | --- | --- |
| 2.8.0 and newer, versions may be skipped | current | only with a backup of Home Assistant made before the update | here, decided by the owner on 2027-01-01 |

The code also migrates entries from version 1 on; that is kept, not promised.

Entry versions of the releases, read from their tags:

| Release         | Entry version | Lowest Home Assistant |
| --------------- | ------------- | --------------------- |
| 2.0.0           | 12            | 2025.10.0             |
| 2.4.0           | 16            | 2026.3.0              |
| 2.6.0, 2.7.0    | 17            | 2026.3.0              |
| 2.8.0, 2.9.0    | 17            | 2026.7.0              |
| 2.10.0, 2.11.0  | 17            | 2026.8.0              |
| 2.12.0          | 17            | 2026.9.0              |
| 2.13.0 - 2.15.0 | 18            | 2026.11.0             |
| 2.16.0          | 18, minor 2   | 2026.11.0             |

Of Home Assistant:

| Lowest version                                            | Newest version                    | Tested with                                   |
| --------------------------------------------------------- | --------------------------------- | --------------------------------------------- |
| 2026.11.0 (`hacs.json`, `HMIP_LOCAL_MIN_HA_VERSION`) | not stated | the version in `requirements_test.txt` for each pull request; lowest and newest, betas included, every night |

## Dependencies

| Needs                       | If it is gone at start                                                                                                                       | If it goes while running                                                                                                 | Code                                                 |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- |
| CCU (direct) | no route or no name server, a taken callback port, any other error: Home Assistant tries again; a refused login starts the re-authentication; a CCU that does not answer: the entry loads and the library connects later | recovery by aiohomematic; entities unavailable; one repair issue and one bus event for each state of an outage | `_async_check_ccu_route`, `_setup_error` in `__init__.py`, `_on_system_status` in `control_unit.py` |
| openccu-loom daemon | not reachable or an HTTP error: Home Assistant tries again; not compatible: final error; refused token: re-authentication | openccu-loom-client reconnects; repair issue and bus event; a refused token starts the re-authentication | `_setup_error` in `__init__.py`, `_on_loom_outage` in `control_unit.py` |
| MQTT, for CUxD and CCU-Jack | logged once; subscribed as soon as the MQTT integration is set up | left to Home Assistant's MQTT integration | `mqtt.py`, `_async_subscribe_mqtt` in `control_unit.py` |
| Pinned Python packages      | setup refused if aiohomematic is older than the pin                                                                                          | -                                                                                                                        | `async_setup_entry`                                  |
| Callback port               | a free port is looked for once per process, unless one is configured                                                                          | see aiohomematic                                                                                                         | `find_free_port` in `async_setup_entry`              |

## Promises

| Event                                     | What the documentation promises                                                                            | Where                                                       |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Restart of Home Assistant                 | the last known state, marked `restored`, until the first valid value; not used again after it              | `docs/homeassistant_integration.md`, FAQ                    |
| Restart of Home Assistant                 | the selections of a siren persist                                                                          | `docs/features/homeassistant_actions.md`                    |
| Daemon not reachable at the start         | Home Assistant tries again on its own                                                                      | `docs/troubleshooting/homeassistant_troubleshooting.md`     |
| Daemon answers the start with an HTTP error | Home Assistant tries again on its own | the same |
| CCU not reachable at the start | the entry works by itself once the CCU is there, however long that takes, and no entity is lost | `docs/homeassistant_integration.md`, decided by the owner on 2027-01-01 |
| CCU restarts while running                | the events `recovering` and `running` are described; that no action is needed is not stated                 | `docs/features/homeassistant_events.md`                     |
| No values after a restart                 | the user reloads the entry                                                                                 | `docs/troubleshooting/homeassistant_troubleshooting.md`, F  |
| Switch of the backend                     | entry, devices and entities are kept                                                                       | `docs/loom.md`, `CLAUDE.md`                                 |
| openccu-lite without its Logic add-on     | programs and system variables stay registered                                                              | `docs/loom.md`                                              |
| CCU backup fails                          | the other locations still get the backup of Home Assistant; no half-finished record stays                  | `docs/features/backup.md`                                   |
| Restore of Home Assistant                 | the CCU is not restored with it                                                                            | `docs/features/backup.md`                                   |
| Restore of Home Assistant on a new machine | not stated                                                                                                | -                                                           |
| Way back to an older release | only with a backup of Home Assistant | `docs/homeassistant_integration.md`, decided by the owner on 2027-01-01 |

## Growth

| What grows with time or use                     | Limit                                                | Code                                   |
| ----------------------------------------------- | ---------------------------------------------------- | -------------------------------------- |
| Backups of the CCU                              | none, the user deletes them                          | `backup_files.py`                      |
| History of configuration changes                | 500 entries                                          | `ConfigChangeLog` in aiohomematic-config |
| Values of action numbers and selects            | the parameters the user has set                      | `number.py`, `select.py`               |
| Files of text displays                          | one per display                                      | `notify.py`                            |
| Editing sessions                                | one per user, channel and paramset; end with the unload | `websocket_api.py`                  |
| Entities without a data point, CCU backend | swept 60 s after the start, at most half of them; repeated every minute until the CCU has answered | `_async_cleanup_orphaned_entity_registry_entries` |
| Entities without a data point, loom backend     | none                                                 | the same                               |
| Callbacks of repair issues                      | the devices that wait; end with the unload           | `repairs.py`, `control_unit.py`        |

## Checks that already run

| Check                                                                 | Covers                                                                                                   | Does not cover                                                                     |
| --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `tests/test_init.py`                                                  | steps of the entry migration, rewriting of `unique_id`s, orphan sweep, failed setup, one reload           | data a former release wrote; the central is a mock in the setup tests               |
| `tests/test_device_registry.py`, `test_entity_ownership.py`           | device identifiers, child devices, two entries with the same device                                      | not examined yet                                                                   |
| `tests/test_entity_adds_on_unload.py`                                 | no entity is left by an unload during the adds                                                           | repeated cycles                                                                    |
| `tests/test_restored_state.py`                                        | restored state until the first valid value                                                               | -                                                                                  |
| `tests/test_loom_serial.py`, `test_config_flow.py`                    | new serial, switch of the backend, one reload per change                                                 | -                                                                                  |
| `tests/test_backup.py` | agent, records, reload, damaged and foreign records | a full disk |
| `tests/test_mqtt.py` | subscribe, unsubscribe, unusable messages | - |
| `tests/test_dependency_pins.py` | the pins of the manifest are the tested ones | - |
| `verify_cleanup` of Home Assistant's test plugin                      | tasks, timers and threads left behind in `tests/`                                                        | replaced in `tests/e2e/conftest.py` and `tests/e2e_browser/conftest.py`            |
| `.github/workflows/e2e-parity.yaml`, every night and for some paths   | both backends and MQTT against a simulated CCU                                                           | outages and restarts                                                               |
| `filterwarnings` in `pyproject.toml`                                  | warnings of SQLAlchemy are errors                                                                        | deprecation warnings of Home Assistant                                             |
| `tests/test_upgrade_from_2_8_0.py` | registries written by release 2.8.0: every entity, `entity_id` and device is kept and alive | the openccu-loom backend |
| `tests/test_outage.py` | repeated states of a long outage, hub entities, late devices and late MQTT, loss of the daemon and of its CCU | a real connection that breaks |
| `.github/workflows/home-assistant-versions.yaml`, every night | the whole test suite on the lowest supported and the newest Home Assistant | - |

## Accepted by decision

| Limit                                                                                                       | Where it is recorded                                          |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| The orphan sweep does not run on the loom backend                                                           | `_async_cleanup_orphaned_entity_registry_entries`             |
| It removes nothing if more than half of the entries would go                                                | `ORPHAN_CLEANUP_MAX_DELETE_RATIO`                             |
| A newer aiohomematic than the pin is accepted                                                               | `async_setup_entry`, `CLAUDE.md`                              |
| The version of the daemon is only logged; a missing capability is the gate                                  | `CLAUDE.md`                                                   |
| An entry never follows a daemon to a new address without a confirmation                                     | `docs/loom.md`                                                |
| A switch of the backend asks for the credentials again                                                      | `CLAUDE.md`                                                   |
| Backups are kept until the user deletes them                                                                | `docs/features/backup.md`, `notes/security/audit-profile.md`  |
| The actions of the integration are missing for a moment while its only entry reloads                        | decided by the owner on 2026-12-30 (#1520)                    |
| The stored CCU backups lie in the configuration folder; restoring Home Assistant replaces them. The documentation says to copy them first | `docs/features/backup.md`, decided by the owner on 2027-01-01 |

## Slices

The topic letters are those of the method's catalogue: A upgrade, B backup, C
interrupted writes, D start and stop, E lost dependencies, F long runs, G locks
and callbacks, H load, I notice and repair, M Python and asyncio, N Home
Assistant integration, O frontend.

| #   | Slice                                                                                       | Files                                                                                                                                                               | Topics           | Last audit |
| --- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | ---------- |
| 1   | Update of the integration and way back: entry, registries, `.storage` files of older releases | `__init__.py`, `const.py`, `support.py`, `control_unit.py` (sweep, hub keys), `number.py`, `select.py`, `notify.py`, `websocket_api.py` (history)                    | A, B, C, I, N    | 2027-01-01, 77f9c058 |
| 2   | Setup, unload, reload, removal: repeated, failing at each step, two entries                 | `__init__.py`, `control_unit.py`, `entity_adds.py`, `generic_entity.py`, `event.py`, `update.py`, `services.py`, `panel.py`, `repairs.py`, `config_flow.py` (validation) | D, F, G, M, N    | 2027-01-01, 84173277 |
| 3   | The CCU, the daemon or MQTT disappears and returns, also at the start of Home Assistant     | `control_unit.py`, `generic_entity.py`, the entity platforms, `mqtt.py`, `loom_serial.py`, `firmware_notice.py`, `diagnosis_repairs.py`                             | E, G, H, I, M, N | 2027-01-01, f42c7edc |
| 4   | Update of Home Assistant: lowest and newest version, pins, deprecations                     | `manifest.json`, `hacs.json`, `requirements_test.txt`, `.github/workflows/`, all uses of Home Assistant's interfaces                                                | A, N             | 2027-01-01, fb80db46 |
| 5   | What it serves to the browser, and its files: panel, editor, sessions, backups              | `panel.py`, `websocket_api.py`, `loom_editor.py`, `firmware_files.py`, `device_icon.py`, `backup.py`, `backup_files.py`                                             | B, C, F, I, N, O | 2027-01-01, bdf7441f |
