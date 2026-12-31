# Security audit profile

What a security audit of this integration starts from. It is the input of the
owner's `security-audit` method, which several repositories share and which is
kept outside this one. The page describes structure, assumptions and decisions.
It never names an open finding.

The integration connects Home Assistant to a Homematic CCU: directly through
aiohomematic, or through the daemon openccu-loom with openccu-loom-client. It
runs inside Home Assistant with all of its rights.

## What it holds

- user name and password of the CCU, or the token of a daemon or a box;
- control of door locks, garage doors, sirens and alarm panels;
- the configuration of every device, backups of the CCU, firmware files;
- files it writes below the configuration folder of Home Assistant.

## Attackers

| Attacker                               | Has                                               | In scope                 |
| -------------------------------------- | ------------------------------------------------- | ------------------------ |
| Home Assistant user without admin      | services, WebSocket commands, entities            | yes                      |
| Device on the network                  | mDNS and SSDP announcements, answers over HTTP    | yes                      |
| Compromised or imitated CCU or daemon  | every answer, name, value, file name and file     | yes                      |
| Author of a name on the CCU            | texts shown in Home Assistant                     | yes                      |
| Author of an issue on GitHub           | text the issue workflows read                     | yes                      |
| Admin of Home Assistant                | everything                                        | no, but no silent traps  |

## Entry points

| Entry point                                  | Protection to verify                                   | Code                                                          |
| -------------------------------------------- | ------------------------------------------------------ | ------------------------------------------------------------- |
| Services                                     | admin only, or a scope for what changes a device       | `services.py`, `notify.py`, `device_action.py`                |
| WebSocket commands                           | `require_scope` or admin on each                       | `websocket_api.py`, `loom_editor.py`, `permissions.py`        |
| Entities                                     | rights of Home Assistant per entity                    | `button.py`, `update.py`, `lock.py`, ...                      |
| Discovery                                    | no credential to an address from the network alone     | `config_flow.py`, `loom_serial.py`                            |
| Configuration, repair and re-authentication  | validated, secrets not logged                          | `config_flow.py`, `repairs.py`, `diagnosis_repairs.py`        |
| Files from the CCU or a daemon               | bare file name, size, folder                           | `backup.py`, `update.py`, `services.py`, `firmware_files.py`  |
| Panel, cards, device icons                   | served files, escaped texts                            | `panel.py`, `device_icon.py`, `frontend/`                     |
| Diagnostics and logs                         | redacted                                               | `diagnostics.py`, `logbook.py`                                |
| MQTT messages                                | topic belongs to the entry                             | `mqtt.py`                                                     |
| Issue workflows, release                     | texts of an issue are data; tag on `main`              | `.github/`                                                    |

## Expected from others

| Module              | Expectation                                                                     |
| ------------------- | ------------------------------------------------------------------------------- |
| Home Assistant      | authenticates the user, enforces entity rights and `require_admin`              |
| aiohomematic        | validates values, bounds the callback server, redacts its logs                  |
| openccu-loom-client | the same for a daemon; never sends a credential to another host                 |
| Frontend repository | renders every text as text; its built files are committed in `frontend/`        |

## Checks that already run

CodeQL, bandit, ruff, pylint and mypy through pre-commit, hassfest, the HACS
check and the tests.

## Slices

| #   | Slice         | Files                                                                                                                        | Last audit |
| --- | ------------- | ---------------------------------------------------------------------------------------------------------------------------- | ---------- |
| 1   | Commands      | `services.py`, `websocket_api.py`, `loom_editor.py`, `permissions.py`, `backup.py`, `firmware_files.py`, `button.py`, `update.py`, `notify.py`, `device_action.py` | none       |
| 2   | Configuration | `config_flow.py`, `__init__.py`, `control_unit.py`, `loom_serial.py`, `repairs.py`, `diagnosis_repairs.py`, `diagnostics.py`, `mqtt.py`, `panel.py`, `device_icon.py`, `support.py` | none       |
| 3   | Entities      | the entity platforms, `generic_entity.py`, `device_trigger.py`, `logbook.py`                                                 | none       |
| 4   | Delivery      | `.github/`, `script/`, `requirements*.txt`, `manifest.json`, `blueprints/`, `Dockerfile.dev`                                 | none       |
