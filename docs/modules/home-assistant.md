# Home Assistant lights

A **Light** button at the top left of the home screen. One press turns on a
scene in Home Assistant (by default `scene.movie`), the next press another one
(`scene.relax`), and so on. The button glows while the first one is on.

| | |
|---|---|
| Installer | **Home Assistant lights** (`HA`), part of NYX |
| Switch | Settings, **Features**, **Home Assistant lights** |
| On the TV | `ha.py` in NYX's app folder; address and token in `/var/lib/webosbrew/atvhome/ha.json` (root only) |

<img src="../images/home-assistant.jpg" alt="Settings, Features, Home Assistant lights" width="720">

## Setup

Needs Home Assistant in the same network and a **long-lived access token**:
in Home Assistant, your profile, **Security**, **Long-lived access tokens**,
**Create token**. `install.sh` asks for the address (for example
`http://192.168.0.10:8123`) and the token. The token goes to the TV only (on
stdin over SSH, then into `ha.json`, readable by root only), never into
`setup.conf`, the NYX config or the page.

Settings, **Features**, **Home Assistant lights**: **First press** and
**Second press** list Home Assistant's scenes to choose from.

## How it works

`ha.py` (Python standard library, run as root through Homebrew Channel's
exec service) calls `POST /api/services/scene/turn_on` and remembers which
scene it turned on last. `ha.py status` never prints the token.

Without a setup, the button says so. If Home Assistant doesn't answer, the
button flashes red.
