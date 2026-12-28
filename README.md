# CachyOS Hyprland dotfiles

My personal Hyprland setup on CachyOS: White and black (used Phos wallpaper as main theme, see link below), lightweight, with several small tools written from scratch.

![Desktop](assets/desktop.png)

![Launcher](assets/launcher.png)

![Terminal](assets/terminal.png)

## Components

| Role | Tool |
| --- | --- |
| Compositor | Hyprland (Lua config), launched with uwsm |
| Bar | Waybar, vertical, with custom Python popups (apps, weather, system, volume, calendar) |
| Launcher and menus | Rofi, rofimoji |
| Notifications | `notifd`, a custom GTK layer-shell daemon |
| Shortcut cheat sheet | `atajos`, generated from the actual keybinds (UI in Spanish) |
| Wallpaper, lock, idle | hyprpaper, hyprlock, hypridle |
| Night light | hyprsunset (5000 K from 19:00 to 07:00) |
| Screenshots | hyprshot + Satty |
| Clipboard | cliphist + wl-clipboard |
| Power menu | wlogout |
| Terminal and shell | kitty, zsh with Powerlevel10k |
| System info | fastfetch, with a wrapper that adapts to the terminal size |
| Editor | Neovim (LazyVim) |
| File manager | Dolphin |
| Browsers | LibreWolf, Helium |
| Cursor | Bibata-Gem, a modified Bibata |

## Hardware

AMD Ryzen 5 7600X, NVIDIA RTX 3060 Ti, 32 GB DDR5, two 1920x1080 monitors.

## Main keybinds

`Super + K` shows the full list.

| Keys | Action |
| --- | --- |
| `Super + Return` | Terminal |
| `Super + Space` | App launcher |
| `Super + E` / `T` | File manager / editor |
| `Super + W` / `Super + Shift + W` | LibreWolf / Helium |
| `Super + Q` | Close window |
| `Super + V` | Clipboard history |
| `Super + A` | Restore notification |
| `Super + L` | Lock screen |
| `Super + Alt + C` | Power menu |
| `Print` | Capture a region |
| `Super + Print` / `Shift + Print` | Capture monitor / window |

## Repository layout

- `home/`: files that mirror `$HOME`
- `paquetes.txt`: every explicitly installed package on my machine
- `gem_cursor.py`: script that builds the Bibata-Gem cursor
- `greeter/`: login screen settings
- `respaldar.sh`: copies my live config into this repository

## Installation

There is no installer. Treat this as a reference and copy only what you need, after backing up your own files.

1. Read `paquetes.txt` and install what you want. It includes hardware-specific packages, so don't install it blindly.
2. Copy the folders you need from `home/` into your `$HOME`.
3. Adapt these settings:
   - Monitor names (`HDMI-A-3`, `HDMI-A-2`) in the Hyprland, hyprlock and Waybar configs. List yours with `hyprctl monitors`.
   - Absolute `/home/moon/` paths. Find them with `grep -rn "/home/moon" ~/.config ~/.zshrc`.
   - Popup and bar positions, which assume 1080p.
4. Add your own images. Wallpapers go in `~/Pictures/Wallpapers/` (`phos.png` for the desktop, `dia.png` for the lock screen) and the fastfetch logo in `~/.config/fastfetch/imagen.png`.

Do not run `respaldar.sh` on a clone unless you have read it: it deletes `home/` and rebuilds it from your own `$HOME`.

The weather widget queries [wttr.in](https://wttr.in), which estimates the location from your IP address.

## Credits

- [Bibata Cursor](https://github.com/ful1e5/Bibata_Cursor) (GPL-3.0). The Bibata-Gem cursor is derived from it and keeps that license.
- [LazyVim](https://github.com/LazyVim/LazyVim) starter for the Neovim config.
- [CachyOS](https://cachyos.org) default shell configuration.

## Wallpapers

Not included in this repository. All rights belong to their respective creators.

- Desktop, Phos (Houseki no Kuni): https://wallhaven.cc/w/ymy58l
- Lock screen, Diamond (Houseki no Kuni): https://imgur.com/a/nZmLwzS
