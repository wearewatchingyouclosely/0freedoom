# Freedoom Zero

A complete, free-to-play Doom-engine shooter for the **M5Stack CardputerZero**.

Sixty-eight levels, playable the moment it installs. There is nothing to supply and no game files to
hunt down — all the levels, monsters, weapons, textures and music ship inside the app.

It runs natively on the 320×170 panel through KMSDRM, with widescreen rendering matched to the screen,
sound and music through the built-in speaker, and saves kept on the device. No desktop, no X server, no
network connection.

![Gameplay](assets/screenshots/02_action.png)

## Controls

| Action | Key | Action | Key |
|---|---|---|---|
| Move forward / back | **F / X** | Fire | **Space** |
| Turn left / right | **Z / C** | Use, open doors | **E** |
| Strafe left / right | **D / G** | Jump | **M** |
| Run (hold) | **Shift** | Strafe (hold) | **Alt** |
| Select weapon | **1** – **7** | Cycle weapons | **,** / **.** |
| Automap | **Tab** | Pause | **P** |
| Menu | **Esc** | Screenshot | **K** |

Menus are driven by the same **F / X / Z / C** cluster, with **Enter** to select. The Fn arrow layer also
works for moving and strafing.

This follows the CardputerZero's own direction cluster rather than WASD — it is where the Fn arrow legend
sits and what the stock apps use, so muscle memory carries between apps.

## Installing

From the CardputerZero Store, or by hand:

```sh
sudo apt-get install ./0freedoom_<version>_arm64.deb
```

Use `apt-get install` rather than `dpkg -i` so the SDL dependencies are resolved.

Settings and saves live in `~/.local/share/0freedoom/`. Screenshots taken with **K** land in
`~/.local/share/0freedoom/screenshots/`.

## What's inside

| Part | Version | Licence |
|---|---|---|
| Engine — [Crispy Doom](https://github.com/fabiangreffrath/crispy-doom) | 7.0 | GPL-2.0-or-later |
| Game data — [Freedoom](https://freedoom.github.io/) | 0.13.0 | BSD-3-Clause |
| Packaging, wrapper and config | — | MIT |

**Freedoom is not Doom.** It is a free, open-source game built for the Doom engine: an original set of
levels, art and sound. No id Software game data is included or required. This project is not affiliated
with or endorsed by id Software or Bethesda; DOOM is their trademark.

## Source for the engine binary

The `.deb` ships the unmodified `crispy-doom` 7.0-1 arm64 binary from Debian trixie. As required by
GPL-2.0-or-later, the complete corresponding source for that binary is available:

```sh
tools/fetch_engine_source.sh 7.0-1
```

or from [sources.debian.org](https://sources.debian.org/src/crispy-doom/7.0-1/). Upstream development
happens at [fabiangreffrath/crispy-doom](https://github.com/fabiangreffrath/crispy-doom). Freedoom's own
licence and credits install alongside the app in `/usr/share/0freedoom/`.

## Building

```sh
python3 tools/gen_config.py          # regenerate the engine config from key names
python3 tools/verify_keys.py         # check every binding resolves through scantokey[]
python3 tools/check_config_split.py  # check each setting is in the file the engine reads
python3 tools/check_store_metadata.py
```

`tools/build_engine.sh` builds the engine from source on the device itself, with no root and no
`-dev` packages installed system-wide; that drops the `libsdl2-net` and `libfluidsynth3` dependencies.

Bindings are written as key *names* and converted to DOS scancodes, because Crispy stores every `key_*`
setting as an original scancode (0–127) and silently unbinds anything ≥ 128. Edit `tools/gen_config.py`,
never the generated `.cfg` files.
