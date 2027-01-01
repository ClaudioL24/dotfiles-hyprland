# CachyOS Hyprland dotfiles

Theme inspired by Phos (Houseki no Kuni) - image links at the bottom.

Hyprland setup on CachyOS: White and black, minimalistic, lightweight, with several small tools.

![Desktop](assets/desktop.png)

![Launcher](assets/launcher.png)

![Terminal](assets/terminal.png)

## Cursor

### Diamond Theme
![Diamond-theme](assets/cursor-dia.png)

### Dark-gem Theme
![Gem-theme](assets/cursor-gem.png)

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
|| Super + ` | Show the keybinding cheatsheet |
| Super + H J K L | Move focus between windows |
| Super + Shift + H J K L | Move the window |
| Super + Ctrl + H / L | Previous / next workspace |
| Super + Ctrl + J | Go to an empty workspace |
| Super + Ctrl + number | Go to workspace |
| Super + Shift + Ctrl + number | Send window to workspace and follow it |
| Super + Shift + Alt + number | Send window to workspace without following |
| Super + T | Toggle split direction |
| Super + Shift + Escape | Lock screen |
| Ctrl + Print | Record a region |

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
- [Claude](https://Claude.ai) did most of the heavy lifting.

## Wallpapers

- Desktop, Phos (Houseki no Kuni): https://wallhaven.cc/w/ymy58l
- Lock screen, Diamond (Houseki no Kuni): https://imgur.com/a/nZmLwzS
