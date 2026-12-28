#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$repo/home"
mkdir "$repo/home"
cd "$HOME"
cp -a --parents .config/{hypr,waybar,rofi,notifd,atajos,wlogout,kitty,uwsm,autostart,nvim,fastfetch} \
  .local/bin/ff .local/share/icons/Bibata-Gem .zshrc .p10k.zsh Pictures/Wallpapers "$repo/home/"
pacman -Qqe > "$repo/paquetes.txt"
find "$repo/home" \( -name .git -o -name __pycache__ -o -name '*.bak' \) -prune -exec rm -rf {} +
