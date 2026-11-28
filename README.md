# NYX for LG TVs

A calmer, faster home screen for rooted LG webOS TVs, plus switches for LG's tracking and bloat. Pick only the parts you
want; everything can be undone.

![NYX with Glass cards](docs/screenshot-glass.jpg)

<sub>Out of the box, with the default wallpaper. Your own pictures come from your phone or a USB stick.</sub>

### In motion

<img src="docs/media/home.webp" alt="Moving around the home screen" width="720">

More: [Settings](docs/media/settings.webp) · [Organize Apps](docs/media/organize.webp) · [Gallery](docs/media/gallery.webp) · [Crop](docs/media/crop.webp)
<sub>(Rendered at 60 fps from NYX's own code; the TV runs at 60 fps too.)</sub>

### LG's own home screen, for comparison

![LG's webOS home screen on the same TV](docs/images/lg-home.jpg)

<sub>The same TV (LG OLED G4, webOS 25), the same apps.</sub>

## What you get

| | |
|---|---|
| **NYX** | Large app cards with sharp logos (or the app's own icon, per app), on dark glass or in brand colours; folders; hold OK to organize; your own wallpapers, a new one every 5 to 60 minutes if you like; Settings in two columns with a live preview; a smooth 60 fps |
| [Pictures](docs/FEATURES.md#pictures) | Your own pictures from a phone (QR code, duplicates spotted, survives the screensaver) or USB; crop, turn, sort; a fullscreen gallery with its own card (CH+ marks favourites); who made each picture |
| [Picture Frame](docs/modules/picture-frame.md) | Your pictures full screen like a framed picture, optionally instead of LG's screensaver; music keeps playing underneath |
| [Plex](docs/modules/plex.md) | Continue Watching above the apps; OK resumes at once |
| [Philips Hue](docs/modules/hue.md) | A Light button for a cinema scene, rooms and lights on the TV |
| [Remote Buttons](docs/modules/remote-buttons.md) | Netflix, Prime, Mic, colour keys ... open any app you choose |
| [Home Assistant lights](docs/modules/home-assistant.md) | A Light button: one press Movie, the next Relaxed |
| [AV receiver button](docs/modules/av-receiver.md) | Sound to the receiver on HDMI eARC with one press |
| [Inputs menu](docs/modules/inputs.md) | All inputs with their names and signal, over whatever is on screen, on a remote button |
| [Privacy lock](docs/modules/privacy-lock.md) | LG's ad, tracking and ACR servers blocked on the TV (skip it with a Pi-hole) |
| [Tracking services](docs/modules/tracking-services.md) | LG's tracking and profiling services stopped |
| [App trimming](docs/modules/app-trim.md) | Two apps in memory instead of LG's five or six preloads |
| [Telnet off](docs/modules/telnet-off.md) | Closes the passwordless root shell that rooting leaves open |

Everything except NYX is a module: choose them in the installer, switch
installed ones on and off on the TV (Settings, Features).

## Install

Your TV must be rooted with SSH access first: [Before you start](docs/PREREQUISITES.md).
Then, on a Linux or macOS computer in the same network:

```bash
git clone https://github.com/RYUJIN-ISO/nyx-for-lg-tv.git
cd nyx-for-lg-tv
./install.sh
```

Pick modules from the checklist or a preset (recommended, everything,
Pi-hole user, minimal). Nothing changes until you confirm.
[More about installing](docs/INSTALL.md), updating and changing modules later.

**Undo:** `./uninstall.sh`, then reboot the TV.

**With an AI assistant:** point it at this repo; [AGENTS.md](AGENTS.md) tells it what to do.

## Documentation

[All documentation](docs/README.md): using NYX, every module in detail
(what it changes on the TV, how it works), troubleshooting.

Tested on an **LG OLED 2024 (OLED65G49LS) with webOS 25 (10.3.1)**. Other
webOS 22+ TVs will most likely work; parts that depend on the model are
skipped when they are missing. Differences are welcome as an issue.

## Credits

- Root access: [Homebrew Channel](https://github.com/webosbrew/webos-homebrew-channel)
  and [dangbro-autoroot](https://azoffshowy.github.io/dangbro); see
  [webosbrew.org](https://www.webosbrew.org).
- Block list: [hugobatista/lg-tv-ad-block](https://github.com/hugobatista/lg-tv-ad-block).
- QR codes: [Nayuki's QR Code generator](https://www.nayuki.io/page/qr-code-generator-library) (MIT), `apps/tv-home/qrcodegen.py`.
- Ideas for phone upload and wallpaper rotation: [ecklf/lg-luma](https://github.com/ecklf/lg-luma).
- Museum prints: public-domain paintings from Wikimedia Commons,
  [prints/CREDITS.md](prints/CREDITS.md).

## License

[MIT](LICENSE). The museum prints are in the public domain
([prints/CREDITS.md](prints/CREDITS.md)); the block list is downloaded from
its own project at install time and keeps its own license.
