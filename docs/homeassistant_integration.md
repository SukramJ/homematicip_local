# Homematic(IP) Local for OpenCCU

This is the comprehensive user guide for the **Homematic(IP) Local for OpenCCU** Home Assistant integration, which connects either directly to the CCU (through aiohomematic) or through an [openccu-loom](loom.md) daemon (Beta).

## Quick Start

- **Installation**: Via the Marketplace (recommended) or manual
- **Documentation**: This guide + [aiohomematic docs](https://sukramj.dev/aiohomematic/)
- **Issues**: [GitHub Issues](https://github.com/sukramj/homematicip_local/issues)
- **Discussions**: [GitHub Discussions](https://github.com/sukramj/homematicip_local/discussions)

## At a Glance

- Local Home Assistant integration for Homematic(IP) hubs (CCU2/3, OpenCCU, OpenCCU Lite, Debmatic)
- No cloud required - fully local communication
- Two backends: direct CCU connection (XML-RPC for control and push state updates, JSON-RPC for names and rooms) or the [openccu-loom backend (Beta)](loom.md)
- Auto-discovery supported for CCU and compatible hubs
- Minimum requirements: Home Assistant 2026.11.0+

## Related Integrations

| Integration                                                                         | Use Case                               |
| ----------------------------------------------------------------------------------- | -------------------------------------- |
| **Homematic(IP) Local for OpenCCU**                                                 | Local control via CCU/OpenCCU          |
| [Homematic(IP) Cloud](https://www.home-assistant.io/integrations/homematicip_cloud) | Cloud control via Access Point         |
| [Homematic IP Local (HCU)](https://github.com/Ediminator/hacs-homematicip-hcu)      | Local control via HmIP-HCU1            |

---

## Installation

### Marketplace (Recommended)

From Home Assistant 2026.11 on, use the Home Assistant **Marketplace**. On earlier versions, the same steps apply in [HACS](https://hacs.xyz).

1. In Home Assistant, open the **Marketplace** and browse the integrations
2. Search for "Homematic(IP) Local for OpenCCU" and install it
3. Restart Home Assistant when prompted

### Manual Installation

1. Copy `custom_components/homematicip_local` to your Home Assistant `config/custom_components` directory
2. Restart Home Assistant

!!! warning "Manual installation does not support automatic updates"

### Updating and going back

You can update from version 2.8.0 or newer directly to the current version; releases in between may be skipped. Devices,
entities and their history are kept.

!!! warning "Going back needs a backup"

    An older release does not know the changes a newer one made to the stored data. Make a Home Assistant backup before
    you update. To go back, restore that backup; installing the older version alone is not supported.

### The CCU is off when Home Assistant starts

Nothing has to be done. The integration connects by itself as soon as the CCU can be reached, however long that takes,
and no entity is lost in the meantime.

---

## Requirements

### Hardware

- CCU2/CCU3
- OpenCCU (formerly RaspberryMatic)
- [OpenCCU Lite](https://github.com/hobbyquaker/openccu-lite) (CCU platform without ReGaHSS; supported through the [openccu-loom backend](loom.md))
- Debmatic
- Home Assistant OS/Supervised with suitable app + communication device

!!! note
    This list is exhaustive. Third-party hubs that reimplement the CCU interfaces (XML-RPC, JSON-RPC, ReGa) are not supported, even if they appear to work. Issues reported against such a setup are closed without further assessment.

**Minimum CCU Firmware:**

- CCU2: 2.61.x
- CCU3: 3.61.x

### Backend Feature Matrix {#backend-feature-matrix}

What a backend offers depends on the system behind it and on the path the integration takes to it. The tables are generated from the feature catalog of [openccu-data](https://github.com/sukramj/openccu-data), the same source the integration reads at runtime: the diagnostics of an entry contain the overview of its own system (`feature_overview`). **Delivery** says how a value reaches Home Assistant: pushed by the system, polled by the integration, or fetched on demand.

**Direct connection** (aiohomematic):

--8<-- "includes/feature_matrix_direct_en.md"

For entries on the openccu-loom backend see the [openccu-loom feature matrix](loom.md#feature-matrix).

- **Create backup** uses OpenCCU's backup script functions; CCU2/CCU3 and their clones do not expose them. See [CCU Backup](features/backup.md).
- **System update check** and **Install system update** are disabled for the OpenCCU Home Assistant App, because the Supervisor manages app updates.

### Firewall and Ports

The ports below apply to the direct CCU connection. An openccu-loom entry only needs the daemon's port (default 8119) or, through an openccu-lite box, the box's web server (443/80).

| Interface       | Purpose                  | Default Port | TLS Port |
| --------------- | ------------------------ | ------------ | -------- |
| BidCos-RF       | Classic wireless devices | 2001         | 42001    |
| HomematicIP     | HmIP wireless and wired  | 2010         | 42010    |
| BidCos-Wired    | Classic wired devices    | 2000         | 42000    |
| Virtual Devices | Thermostat groups        | 9292         | 49292    |
| JSON-RPC        | Names and rooms          | 80           | 443      |

!!! note "XML-RPC Callback"
The integration starts a local XML-RPC server within Home Assistant. The CCU must be able to connect to this server for state updates.

    **Docker users**: Use `network_mode: host` or configure `callback_host` and `callback_port_xml_rpc` in Advanced Options.

!!! info "How callbacks work"
The CCU pushes device events (button press, temperature change, etc.) to Home Assistant via XML-RPC callbacks. This requires the CCU to reach HA on a specific port. If this connection fails (firewall, Docker network, wrong IP), commands to devices still work but state updates stop arriving.

### Authentication

- Authentication is **always** passed to the Homematic hub
- **Recommended**: Enable authentication for XML-RPC communication on CCU (Settings → Control Panel → Security → Authentication)
- The account **must have admin privileges**
- Allowed password characters: `A-Z`, `a-z`, `0-9`, and `.!$():;#-`

!!! warning "Special characters"
Characters like `ÄäÖöÜüß` work in the CCU WebUI but are **not supported** by XML-RPC servers.

---

## Configuration

### Adding the Integration

[Add Integration](https://my.home-assistant.io/redirect/config_flow_start?domain=homematicip_local){ .md-button .md-button--primary }

Or manually:

1. Go to **Settings** → **Devices & Services**
2. Click **Add Integration**
3. Search for "Homematic(IP) Local for OpenCCU"

### Configuration Flow

```
Step 0: Select Backend → Step 1: CCU Connection → Hub Detection → Step 2: TLS & Interfaces → Finish or Configure Advanced
```

#### Step 0: Select Backend

Adding the integration always opens the menu **Select backend**:

- **Connect directly to a CCU (aiohomematic)** — the steps below.
- **Connect to an openccu-loom daemon (Beta)** — see [openccu-loom Backend](loom.md#setting-up).

A CCU found by discovery skips this menu and starts at Step 1.

#### Step 1: CCU Connection

| Setting           | Description                             | Example           |
| ----------------- | --------------------------------------- | ----------------- |
| **Instance Name** | Unique identifier (lowercase, a-z, 0-9) | `ccu3`            |
| **Host**          | CCU hostname or IP address              | `192.168.1.50`    |
| **Username**      | Admin username (case-sensitive)         | `Admin`           |
| **Password**      | Admin password (case-sensitive)         | `MySecurePass123` |

!!! warning "Instance Name"
The instance name is a unique identifier for your HA installation when communicating with the CCU.

    - It has **no relation** to the CCU's hostname
    - You **can change** the CCU's IP address anytime
    - You **must not change** the instance name after setup (entities will be recreated, losing history)

    **Example**: You have two Home Assistant instances (production and test) connected to the same CCU. Each needs a unique instance name so the CCU can route events to the correct callback URL. If both use the same name, only one receives events -- causing the other to appear disconnected.

#### Automatic Backend Detection

After entering credentials, the integration automatically detects:

- Backend type (CCU2, CCU3, OpenCCU, Debmatic)
- Available interfaces (HmIP-RF, BidCos-RF, BidCos-Wired, Virtual Devices, CUxD, CCU-Jack)
- TLS configuration

Before the user name and password are sent, Home Assistant checks whether the CCU offers TLS. If it does not, a dialog says so and waits for your confirmation.

#### Step 2: TLS & Interfaces

| Setting        | Default       | Description                                          |
| -------------- | ------------- | ---------------------------------------------------- |
| **Use TLS**    | Auto-detected | Without TLS, the password is sent unencrypted        |
| **Verify TLS** | Auto-detected | Enable only with valid (non-self-signed) certificate |

**Interface Selection:**

| Interface             | Enable If You Have...                 |
| --------------------- | ------------------------------------- |
| HomematicIP (HmIP-RF) | HomematicIP wireless or wired devices |
| Homematic (BidCos-RF) | Classic Homematic wireless devices    |
| BidCos-Wired          | Classic Homematic wired devices       |
| Heating Groups        | Thermostat groups configured in CCU   |
| CUxD                  | CUxD add-on installed                 |
| CCU-Jack              | CCU-Jack software installed           |

---

## Advanced Options

Access via **Configure advanced options** during setup or **Configure** after setup.

### Callback Settings (Docker/Network)

| Setting                              | Purpose                                                  |
| ------------------------------------ | -------------------------------------------------------- |
| **Callback Host**                    | IP address the CCU uses to reach HA                      |
| **Callback Port (XML-RPC)**          | Port for state updates from CCU                          |
| **Listen on all network interfaces** | Opens the callback port in every network of this machine |

!!! warning "Listen on all network interfaces"
    The callback port asks for no sign-in. If you switch this on, make sure that the port cannot be reached from other networks, for example with a firewall.

!!! tip "Docker Users"
**Recommended**: Use `network_mode: host`

    **Alternative**: Set Callback Host to your Docker host's IP and configure port forwarding

### System Variables & Programs

| Setting                         | Default | Description                      |
| ------------------------------- | ------- | -------------------------------- |
| **Enable System Variable Scan** | `true`  | Fetch system variables from CCU  |
| **System Variable Markers**     | All     | Filter which variables to import |
| **Enable Program Scan**         | `true`  | Fetch programs from CCU          |
| **Scan Interval**               | 30s     | How often to poll for changes    |

**Markers:**

- **HAHM** - Creates writable entities (switch, select, number, text)
- **MQTT** - Enables push updates via MQTT (requires CCU-Jack)
- **HX** - Custom marker for your own filtering
- **INTERNAL** - Includes CCU-internal variables/programs

### MQTT Integration

| Setting         | Default   | Description                                                  |
| --------------- | --------- | ------------------------------------------------------------ |
| **Enable MQTT** | `false`   | Enable for CCU-Jack and CUxD callback events                 |
| **MQTT Prefix** | _(empty)_ | MQTT prefix used for CCU-Jack bridge; each CCU needs its own |

### Device Behavior

| Setting                               | Default | Description                                       |
| ------------------------------------- | ------- | ------------------------------------------------- |
| **Enable Sub-Devices**                | `false` | Split devices with multiple channel groups        |
| **Use Group Channel for Cover State** | `true`  | Use group channel for cover position              |
| **Restore Last Brightness**           | `false` | Lights turn on at last brightness instead of 100% |

### Command Throttling

Controls the minimum delay between consecutive device commands sent over each RF interface. This ensures smooth operation and helps prevent packet loss, especially during bulk operations such as automations that control many devices at once (e.g. "all lights off").

| Setting                       | Default | Range       | Description                                              |
| ----------------------------- | ------- | ----------- | -------------------------------------------------------- |
| **Command Throttle Interval** | `0.1`s  | 0.0 - 5.0 s | Minimum pause between consecutive commands per interface |

When set to a positive value, outgoing commands (`set_value`, `put_paramset`) are rate-limited so that at least the configured number of seconds elapse between consecutive commands on the same RF interface. Each interface (HmIP-RF, BidCos-RF, etc.) has its own independent throttle. Set to `0.0` to disable throttling entirely.

!!! tip "When to increase throttling"  
 If you notice that commands are occasionally lost when controlling many devices at once (e.g. a "good night" scene), try increasing the throttle interval. A value of `0.5`s is a good starting point for most installations.

!!! note "RF Duty Cycle"
Every Homematic RF interface has a legal limit on how much airtime it can use (duty cycle). Sending many commands in quick succession can temporarily exhaust this limit, causing the CCU to reject further commands until the duty cycle recovers. Throttling spreads commands over time to avoid hitting this limit.

---

## System Variables & Programs

### Entity Types by Variable Type

| CCU Type         | Default Entity       | With HAHM Marker     |
| ---------------- | -------------------- | -------------------- |
| Character String | `sensor` (read-only) | `text` (editable)    |
| List of Values   | `sensor` (read-only) | `select` (dropdown)  |
| Number           | `sensor` (read-only) | `number` (slider)    |
| Logic Value      | `binary_sensor`      | `switch` (togglable) |
| Alarm            | `binary_sensor`      | `switch` (togglable) |

### Making Variables Writable

Add `HAHM` to the variable's description field in CCU:

1. In CCU, edit your system variable
2. In "Description", add `HAHM` (uppercase)
3. Save and reload the integration in HA

### Filtering with Markers

Without markers, all variables are imported as **disabled** entities. With markers configured in Advanced Options, only marked variables are imported as **enabled** entities.

---

## Device Support

Devices are integrated by automatically detecting available parameters and creating suitable entities. For complex devices (thermostats, covers), custom mappings provide better representation.

### Deactivated Entities

Many entities are created **disabled** initially. Enable them in the entity's advanced settings if needed.

### Missing Device Support

If a new device model doesn't have proper custom entities:

1. Verify the device is working in CCU
2. Report at [Homematic(IP) Local Issues](https://github.com/sukramj/homematicip_local/issues)
3. Include device export (use `homematicip_local.export_device_definition` action)

---

## Device Firmware Updates {#device-firmware-updates}

Every device that the CCU reports as updatable gets an **Update** entity. Which backends support this is listed in the [Backend Feature Matrix](#backend-feature-matrix).

### What the Update Entity Shows

| Field                             | Devices on HmIP-RF                                                                                             | Devices on BidCos-RF / BidCos-Wired                 |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| Installed version                 | Firmware version reported by the CCU                                                                           | Firmware version reported by the CCU                |
| Latest version                    | The available firmware, but only in the states `READY_FOR_UPDATE`, `DO_UPDATE_PENDING` and `PERFORMING_UPDATE` | The available firmware as soon as the CCU names one |
| In progress                       | In the states `DO_UPDATE_PENDING` and `PERFORMING_UPDATE`                                                      | Never shown                                         |
| Attribute `firmware_update_state` | The firmware state as reported by the CCU                                                                      | The firmware state as reported by the CCU           |

In every other state (for example `NEW_FIRMWARE_AVAILABLE` or `DELIVER_FIRMWARE_IMAGE`) an HmIP-RF device reports its installed version as the latest version, so Home Assistant does not offer an update yet.

### Installing an Update

**Install** on the Update entity sends the install command for this device to the CCU. The same command is available as the **Update** button in the firmware table of the [Device Configuration Panel](features/config_panel.md#firmware).

### When the Status Is Refreshed

Firmware data is part of the device description, not a device parameter. It therefore does not arrive with the regular value events; the integration re-reads it from the CCU at these moments:

| Trigger                                         | When                                 | Devices                                                                   |
| ----------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------- |
| Update started from Home Assistant              | 10 seconds later, then 60 seconds on | The device being updated                                                  |
| Check for running updates                       | Every 5 minutes                      | Devices in `READY_FOR_UPDATE`, `DO_UPDATE_PENDING` or `PERFORMING_UPDATE` |
| Check for firmware being delivered              | Every hour                           | Devices in `DELIVER_FIRMWARE_IMAGE` or `LIVE_DELIVER_FIRMWARE_IMAGE`      |
| General check                                   | Every 6 hours                        | All updatable devices                                                     |
| CCU notifies a firmware change (`updateDevice`) | On notification                      | The notified device is reloaded                                           |
| Manual refresh                                  | On demand                            | See below                                                                 |

The intervals are fixed and cannot be configured in the integration.

An update that takes longer than the two refreshes after the start is picked up by the 5-minute check. Until then the Update entity can still show the update as pending or in progress although the device has already finished.

To refresh immediately:

- Call [`homematicip_local.update_device_firmware_data`](features/homeassistant_actions.md#homematicip_localupdate_device_firmware_data) (all devices).
- Call `homeassistant.update_entity` for the Update entity (this device only).
- Click **Refresh Firmware Data** in the [Device Configuration Panel](features/config_panel.md#firmware).

---

## Adding New Devices (Pairing)

### Install Mode

The integration provides buttons to activate install mode:

- **Activate Install Mode HmIP-RF** - For HomematicIP devices
- **Activate Install Mode BidCos-RF** - For classic Homematic devices

Duration sensors show remaining pairing time.

### Repair Notification Process

When you pair a new device:

1. **Pair device** with CCU (via CCU interface)
2. **(Recommended) Name device** in CCU with a meaningful name
3. **Check HA Repairs** - Settings → System → Repairs
4. **Confirm or name** the device in the repair dialog
5. Device and entities are created with proper names

!!! tip "Naming Strategy"
Name devices in CCU first. The integration uses CCU names, and you get clean entity IDs like `sensor.living_room_thermostat_temperature` instead of `sensor.vcu1234567_temperature`.

### Inbox Sensor

The **Inbox** sensor shows devices waiting in the CCU inbox.

---

## Button Devices & Events

### Why No Button Entities?

Physical buttons don't have persistent state. Button presses are handled as **events**, not entities.

### Using Buttons in Automations

1. Create an automation
2. Trigger type: **Device**
3. Select your button device
4. Choose the trigger: "Button 1 pressed", "Button 2 long pressed", etc.

### Enabling Button Events (HomematicIP)

For HomematicIP remotes (WRC2, WRC6, SPDR, KRC4, HM-PBI-4-FM):

**Option A - Action:**

```yaml
action: homematicip_local.create_central_links
target:
  device_id: YOUR_DEVICE_ID
```

**Option B - CCU Interface:**

1. CCU → Settings → Devices
2. Click "+" next to your remote
3. Click the button channel → "activate"

**To disable:** Use `homematicip_local.remove_central_links`

---

## Events

The integration fires events on the Home Assistant event bus that automations can trigger on:

| Event type                                       | Fired when                                      |
| ------------------------------------------------ | ----------------------------------------------- |
| `homematic.keypress`                             | A button on a device is pressed                 |
| `homematic.impulse`                              | A device reports an impulse                     |
| `homematic.device_error`                         | An `ERROR*` / `SENSOR_ERROR*` parameter changes |
| `homematic.device_availability`                  | A device becomes reachable or unreachable       |
| `homematicip_local.optimistic_rollback`          | An optimistic value was rolled back             |
| `homematicip_local.central_state_changed`        | The central changes its health state            |
| `homematicip_local.interface_connection_changed` | An interface connects or disconnects            |

!!! note "Service messages are not events"
CCU service messages such as `CONFIG_PENDING`, `UPDATE_PENDING` or `STICKY_UNREACH` are **not**
delivered as events. Use the hub sensor `sensor.<instance>_hub_service_messages` for those.

See [Events Reference](features/homeassistant_events.md) for the triggering parameters and the
full payload of every event.

---

## Actions Reference

See [Actions](features/homeassistant_actions.md) for the complete action reference including:

- Device value operations (`get_device_value`, `set_device_value`)
- Paramset operations (`get_paramset`, `put_paramset`)
- Schedule management (`set_schedule`, `set_schedule_profile`, `copy_schedule`)
- Siren control (`turn_on_siren`, `play_sound`)
- System variables (`get_variable_value`, `set_variable_value`)
- And more...

---

## CUxD & CCU-Jack

### Communication Methods

| Device Type | Default                | With MQTT           |
| ----------- | ---------------------- | ------------------- |
| CUxD        | JSON-RPC polling (15s) | MQTT push (instant) |
| CCU-Jack    | JSON-RPC polling (15s) | MQTT push (instant) |

### Setting Up MQTT

**Prerequisites:**

1. CCU-Jack installed on CCU
2. HA connected to MQTT broker
3. MQTT integration configured in HA

**Configuration:**

1. Advanced Options → Enable MQTT: `true`
2. MQTT Prefix: _(leave empty for direct connection)_

!!! note "Support Policy"
CUxD/CCU-Jack differences from original hardware behavior are **not considered bugs**. Use HA templates to adapt if needed.

---

## Troubleshooting

### Quick Checklist

| Check            | How to Verify                                          |
| ---------------- | ------------------------------------------------------ |
| HA logs reviewed | Settings → System → Logs → Filter: `homematicip_local` |
| Ports open       | Test with ping, telnet to port 2010                    |
| CCU reachable    | CCU web interface accessible                           |
| Admin user       | User has administrator privileges                      |
| Valid password   | Only allowed characters used                           |

### Docker Issues

| Problem                     | Solution                              |
| --------------------------- | ------------------------------------- |
| No state updates            | Set `callback_host` to Docker host IP |
| Connection refused          | Use `network_mode: host`              |
| Multiple instances conflict | Ensure unique `instance_name`         |

### Getting Help

1. Read the [full troubleshooting guide](troubleshooting/homeassistant_troubleshooting.md)
2. Search existing issues in [Homematic(IP) Local](https://github.com/sukramj/homematicip_local/issues) and, for older reports, in [aiohomematic](https://github.com/sukramj/aiohomematic/issues)
3. Ask in [discussions](https://github.com/sukramj/homematicip_local/discussions)
4. Open an issue with: HA version, integration version, CCU type/firmware, logs, steps to reproduce

---

## FAQ

**Q: Entity shows "unavailable"**

The entity might be disabled. Go to Settings → Entities → find the entity → Enable.

**Q: Entity shows "unknown"**

The CCU has no valid value for it yet, for instance after its restart or for a battery device that has not reported since. The entity shows the value with the next report of the device.

**Q: What does an entity show after a restart of Home Assistant?**

Until the CCU delivers a valid value, the entity shows its last known state; the attribute `value_state` is `restored` during that time. That state can be out of date, also for locks, garage doors, contacts, detectors, sirens and valves. In an automation that must not act on it, check that `value_state` is `valid`. After the first valid value the old state is not used again.

**Q: Button presses don't trigger automation**

HomematicIP buttons need central links. See [Enabling Button Events](#enabling-button-events-homematicip).

**Q: New device added to CCU but doesn't appear in HA**

Check **Settings → System → Repairs** for the device notification.

**Q: How do I change a device name?**

| Goal                 | Method                                 |
| -------------------- | -------------------------------------- |
| Change in HA only    | Settings → Devices → Edit name         |
| Sync from CCU        | Rename in CCU → Reload integration     |
| Change entity ID too | Delete device → Rename in CCU → Reload |

**Q: My CCU has many system variables but I only see a few**

System variables are imported as disabled entities. Enable them in Settings → Entities → Show disabled, or use markers to auto-enable.

---

## See Also

- [openccu-loom Backend](loom.md)
- [Actions Reference](features/homeassistant_actions.md)
- [Device Configuration Panel](features/config_panel.md)
- [Climate Schedule Card](features/climate_schedule_card.md)
- [Schedule Card](features/schedule_card.md)
- [Status Cards](features/status_cards.md)
- [Calculated Climate Sensors](features/calculated_climate_sensors.md)
- [Naming Conventions](advanced/homeassistant_naming.md)
- [Troubleshooting Guide](troubleshooting/homeassistant_troubleshooting.md)
