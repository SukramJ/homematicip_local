# openccu-loom Backend (Beta)

Homematic(IP) Local for OpenCCU talks to your Homematic hub through one of two backends:

| Backend | Connects to | Use it for |
| --- | --- | --- |
| **Direct CCU connection** (aiohomematic) | the CCU itself (XML-RPC, JSON-RPC) | CCU2/3, OpenCCU, Debmatic — the recommended setup |
| **openccu-loom** (Beta) | an [openccu-loom](https://sukramj.dev/openccu-loom/) daemon, which owns the CCU connection | [OpenCCU Lite](https://github.com/hobbyquaker/openccu-lite), and anyone who already runs the daemon |

!!! warning "Beta"
    The openccu-loom backend has been running in production at the developer's home for months, but not yet in many different installations. Try it on a test system first; feedback is very welcome. [Introducing openccu-loom](loom_introduction.md) shows the advantages and who it is for. The direct CCU connection remains the recommended setup. Every place in the setup dialogs that leads to the loom backend says "Beta".

With openccu-loom, the daemon owns the interfaces, the callbacks, the system variable markers and the scanning. Home Assistant needs no callback port and no XML-RPC access to the CCU — it talks to the daemon over HTTP(S) and a WebSocket.

---

## Setting up {#setting-up}

### Step 0: Choose the backend

**Settings** → **Devices & Services** → **Add Integration** → "Homematic(IP) Local for OpenCCU" always opens the menu **Select backend**:

- **Connect directly to a CCU (aiohomematic)** — continues with the [CCU setup](homeassistant_integration.md#configuration-flow).
- **Connect to an openccu-loom daemon (Beta)** — continues below.

Discovery cards skip this menu: a CCU found over SSDP goes straight to the CCU setup, a daemon announcing itself over mDNS straight to its sign-in page.

### Finding the daemon

After choosing openccu-loom, Home Assistant looks for daemons on the local network for three seconds:

- **None found** → the manual form (next section).
- **One or more found** → **Select daemon**, a list of `<name> (<host>:<port>)` entries plus **Manual entry**.

A daemon that cannot announce itself over mDNS — for example when Home Assistant runs in a Docker bridge network — is set up through the manual form.

### Manual form

| Field | Default | Meaning |
| --- | --- | --- |
| **Integration instance name** | — | Name of the entry. Must be unique. |
| **Daemon hostname/IP address** | — | The daemon's host — or the openccu-lite box it runs on. |
| **Daemon port** | blank = 8119 | Not used through an openccu-lite box: there the box's web server port applies (443 with TLS, 80 without). |
| **Use TLS (HTTPS/WSS)** | on | See below. |
| **Verify TLS certificate** | on | Switch off for a self-signed certificate. |
| **Create sub-device entities** | on | Splits devices with several channel groups into a main device with sub devices. |

**HTTPS first.** On submit, Home Assistant asks two places at once which sign-in they accept: the daemon on its port, and the web server of an openccu-lite box on the same host (443, or 80 without TLS). The daemon's answer wins; the box's answer counts only when the daemon's port did not answer.

- **Use TLS on** → only HTTPS is tried.
- **Use TLS off** → HTTPS is tried first, then plain HTTP. The scheme that answered is stored with the entry.

Out of the box the daemon serves plain HTTP on port 8119. With **Use TLS** left on, such a daemon does not answer and the form shows *Cannot connect to CCU …* — switch TLS off and submit again. Without TLS the sign-in page asks you to confirm **Use this connection without encryption**; until then no token is sent and no pairing starts.

A certificate that Home Assistant does not trust never leads to plain HTTP, and the check is not repeated without verification. The form says so; for a self-signed certificate of your own system switch **Verify TLS certificate** off. A daemon set up from its discovery card or picked from the network search verifies the certificate; if that fails, the manual form opens with the address filled in. Afterwards it can be changed under **Configure → Daemon connection**.

### Signing in

The next page — **Sign in to the OpenCCU-Loom daemon (Beta)** — shows only the sign-in methods the daemon offers. A daemon that does not say what it offers (older daemons) gets all fields, plus the switch **Through an openccu-lite box** — switch it on when the host is a box. An entry holds exactly one credential.

| Method | How |
| --- | --- |
| **API bearer token** | Paste a token created on the daemon's web UI under **Settings → API tokens**. |
| **Pair with the daemon** | Tick the box and submit. Home Assistant shows a six-digit code; type it on the daemon's web UI under **Settings → API tokens**. The request expires after five minutes. |
| **openccu-lite box token** | Only when the daemon runs on an openccu-lite box (openccu-lite 1.0.0-dev.36 or newer). Paste a box API token with the scope `addon:openccu-loom` (or Full access), created on the box's token page. |
| **Pair with the box** | Leave the box token empty. Home Assistant shows a code; the box's administrator compares it on the box's status page and approves the request. Expires after five minutes. |

Through an openccu-lite box the box token is the **only** credential: the host is the box, TLS refers to the box's web server, and the API token stays empty.

!!! info "Operator and admin tokens"
    Paired tokens — from the daemon or from the box — carry **operator** rights. That covers device control. Creating a CCU backup, installing a system update, clearing the cache, recording a session and removing a device need an **admin** token. For an entry that connects to the daemon directly: create one on the daemon's web UI (**Settings → API tokens**) and paste it in the entry's [connection settings](#changing-the-connection). An entry through an openccu-lite box has no API-token field — the box token is its only credential: create a box API token with **Full access** on the box's token page and paste it as the entry's box token in the connection settings. Without admin rights these actions fail with a hint saying so; for a device removal the hint is in the Home Assistant log.

After signing in, Home Assistant asks the daemon for the CCUs it serves.

### Choosing the CCU

- **One CCU** → the entry is created right away.
- **Several CCUs** → **Select CCU** lists them as `<name> (<serial>)`.

The entry is keyed on the CCU's **serial number**:

- That CCU already has an openccu-loom entry → *Entry with the serial … is already configured*.
- That CCU already has a direct-CCU entry → after you confirm it, the existing entry switches backend in place ([see below](#switching-backends)).
- Otherwise a new entry is created. Its title is the instance name from the manual form, or the CCU name the daemon reports; if another entry already has that name, a number is added.

---

## Discovery

A daemon announces itself over mDNS (`_openccu-loom._tcp`). Home Assistant then shows a discovery card titled `<name>/<host> (openccu-loom Beta)`; opening it shows the name and address and waits for your confirmation, because anybody in the network can send such an announcement. Home Assistant contacts the daemon only then, and the sign-in page follows.

At most ten found daemons wait at a time; further ones appear once you have set up or ignored some.

The card does **not** appear when every CCU the daemon announces already has an openccu-loom entry. A CCU that is only configured on the direct-CCU backend keeps the card visible — that card is the way to switch it to openccu-loom.

### "OpenCCU-Loom moved?" {#openccu-loom-moved}

An entry never follows a daemon to a new address on its own. If a daemon serving the entry's CCU announces itself at another host or port, a discovery card `<name>/<new host> (openccu-loom Beta)` appears — it looks like a card for a new daemon. Opening it shows the dialog **OpenCCU-Loom moved?**:

> A daemon serving {serial} announced itself at {new}. The entry {name} talks to {old}.
> Switch only if you moved the daemon there yourself: the entry's sign-in token is sent to the new address.

Confirming updates host and port and reloads the entry. Ignore the card if you did not move the daemon. An entry that knows its daemon's installation id ignores announcements from another daemon serving the same CCU. If that other daemon serves only CCUs that are already set up, no card appears for it at all.

---

## Switching backends {#switching-backends}

Setting up a CCU that is already configured on the **other** backend switches the existing entry in place. The dialog **Switch the existing entry?** first shows the old and the new address; the entry stays as it is until you confirm. The dialog ends with *Backend switched for the already configured CCU. The existing entry keeps its settings, entities and history.*

| | Direct CCU → openccu-loom | openccu-loom → direct CCU |
| --- | --- | --- |
| **How** | Run the openccu-loom setup (manual form or discovery card) for that CCU | Run the direct-CCU setup ("Connect directly to a CCU") to the end for that CCU |
| **Kept** | Entry, instance name, devices with their areas and automations, entities and history, advanced settings (an existing sub-device setting wins over the form) | Entry, instance name, devices, entities and history; advanced settings are merged, the values from this setup win |
| **Dropped** | CCU username and password | Daemon token and box token |
| **You enter** | The daemon's sign-in | CCU host, username, password and the interface selection |

An entry only ever holds the credentials of its current backend. Switching back means signing in again on that backend.

---

## Changing an entry

### Options

**Configure** on an openccu-loom entry offers:

| Menu item | Content |
| --- | --- |
| **Daemon connection** | Host, port, TLS, certificate check, and the entry's credential — the box token for an entry through an openccu-lite box, the API token otherwise. The credential field starts empty; left empty, the stored one stays. Switching between box and direct connection is not possible here. |
| **Advanced settings** | System notifications and sub devices — the other advanced options belong to the daemon. |
| **Schedule editing** | Allow non-admin users to edit schedules. |

### Changing the connection {#changing-the-connection}

**Daemon connection** in the options and **Reconfigure** on the entry use the same form. Before anything is saved, Home Assistant connects to the daemon with the new values. A wrong host, port or token is answered on the form with *Cannot connect to CCU …* or *Authentication failed for CCU …* (the text says CCU, it means the daemon); nothing is stored until the daemon accepts the connection. If the daemon serves other CCUs than the one of this entry, the dialog **Different CCU?** asks before the entry changes. These forms use the TLS switch exactly as set — there is no HTTPS-first fallback.

### Signing in again {#signing-in-again}

When the daemon rejects the entry's credential at startup, Home Assistant starts a **reauthentication**:

- **Sign in to the OpenCCU-Loom daemon again** — paste a new API token or pair again. A pasted or paired token is checked against the daemon before it is stored.
- **Pair with the openccu-lite box** — for an entry through a box: submit and let the box's administrator approve the request.

---

## Feature matrix {#feature-matrix}

What the daemon offers depends on the system behind it and, for an openccu-lite box, on the token's scopes. The table is generated from the feature catalog of [openccu-data](https://github.com/sukramj/openccu-data); the daemon reports the same states for its own system, and the diagnostics of an entry contain them (`feature_overview`). For the direct connection see the [backend feature matrix](homeassistant_integration.md#backend-feature-matrix).

--8<-- "includes/feature_matrix_loom_en.md"

## Differences from the direct CCU connection {#differences-from-the-direct-ccu-connection}

### Options only on the direct-CCU backend

The daemon owns interfaces, callbacks, markers and scanning, so these options exist only on a direct-CCU entry:

- callback host and port, listening on all IPs
- MQTT (CUxD / CCU-Jack)
- command retries and command throttling
- UN-IGNORE parameters
- disable configuration panel
- restore last light brightness, cover group-channel state
- optional settings (experimental features)
- the option pages **TLS & interfaces** and **Programs & system variables**

### Sub devices

Sub devices are **on** by default for a new openccu-loom entry and **off** for a new direct-CCU entry.

### Alarm control panel

The `alarm_control_panel` platform exists only on the openccu-loom backend. All alarm panels of the daemon share one device, "OpenCCU-Loom Alarm"; each panel is an entity on it and gets a button to reset motion.

### Device configuration panel

On an openccu-loom entry the [configuration panel](features/config_panel.md) shows the **daemon's own device editor** instead of its own pages for device and channel configuration, change history, device links and the schedule device list; the integration refuses its own commands for those pages there. A daemon without the editor component leaves the editor off for that entry. The editor runs in your browser with your rights, so the integration loads it only with a valid signature of an openccu-loom release; this needs openccu-loom 0.131.0 or newer.

The **Visit** link on a device page leads to the device in the daemon's web UI. It uses the public address the daemon reports; without one it is derived from the connection address and can be wrong behind a proxy.

### System variables and programs without a hub

On openccu-lite without its Logic add-on the daemon serves no hub. The entities of system variables and programs then stay registered under their keys instead of being removed, and are picked up again when the add-on runs — reload the entry if they stay unavailable.

---

## See also

- [Troubleshooting: openccu-loom](troubleshooting/homeassistant_troubleshooting.md#o-openccu-loom-backend)
- [OpenCCU-Loom documentation](https://sukramj.dev/openccu-loom/)
- [User Guide](homeassistant_integration.md)
