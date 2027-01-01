#!/usr/bin/env bash
UMBRAL=15

# El mouse puede tardar en responder al arrancar: se intenta varias veces
for intento in {1..6}; do
  sleep 10
  nivel=$(solaar show G305 2>/dev/null | grep -m1 -oP 'Battery: \K[0-9]+(?=%)')
  [[ -n $nivel ]] && break
done

if [[ -n $nivel ]] && ((nivel <= UMBRAL)); then
  notify-send -u critical "Batería del mouse baja" "G305 al ${nivel}%. Cambia la pila."
fi
