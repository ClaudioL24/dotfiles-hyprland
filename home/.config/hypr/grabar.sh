#!/usr/bin/env bash
# Si ya está grabando, detiene y guarda
if pgrep -f '^gpu-screen-recorder' >/dev/null; then
    pkill -INT -f '^gpu-screen-recorder'
    notify-send "Grabación guardada" "En ~/Videos/Grabaciones"
    exit 0
fi

dir="$HOME/Videos/Grabaciones"
mkdir -p "$dir"
archivo="$dir/grab-$(date +%Y%m%d-%H%M%S).mp4"

if [ "$1" = "region" ]; then
    zona=$(slurp -f "%wx%h+%x+%y") || exit 0
    fuente=(-w region -region "$zona")
else
    fuente=(-w "$(hyprctl monitors -j | jq -r '.[] | select(.focused) | .name')")
fi

notify-send -t 1500 "Grabando..." "Repite el atajo para detener"
sleep 2
exec gpu-screen-recorder "${fuente[@]}" -f 60 -a default_output -o "$archivo"
