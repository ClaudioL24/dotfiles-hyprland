-- Lee los atajos ejecutando variables.lua y binds.lua con un "hl" simulado.
-- Salida: sección <TAB> tecla <TAB> descripción
local dir = os.getenv("HOME") .. "/.config/hypr/"
package.path = dir .. "?.lua;" .. package.path

local function node(path)
  return setmetatable({}, {
    __index = function(_, k) return node(path == "" and k or path .. "." .. k) end,
    __call = function(_, arg) return { dsp = path, arg = arg } end,
  })
end

local binds = {}
hl = setmetatable({
  dsp = node(""),
  bind = function(keys, action, opts) binds[#binds + 1] = { keys, action, opts or {} } end,
}, { __index = function() return function() end end })

require("config.variables")
require("config.binds")

local dirs = { left = "izquierda", right = "derecha", up = "arriba", down = "abajo",
               l = "izquierda", r = "derecha", u = "arriba", d = "abajo" }

local function monitor(m)
  if m == MONITOR1 then return "monitor principal" end
  if m == MONITOR2 then return "monitor secundario" end
  return m == "+1" and "monitor siguiente" or "monitor anterior"
end

local function workspace(w)
  w = tostring(w)
  local names = { ["m+1"] = "workspace siguiente", ["m-1"] = "workspace anterior",
                  emptym = "workspace vacío", special = "workspace especial" }
  if names[w] then return names[w] end
  return "workspace " .. (w:gsub("^m~", ""))
end

-- primer patrón que coincide con el comando
local commands = {
  { "rofi %-show drun", "Apps", "Lanzador de aplicaciones" },
  { "rofi %-show window", "Ventanas", "Cambiar de ventana" },
  { "rofimoji", "Utilidades", "Emojis" },
  { "cliphist", "Utilidades", "Historial del portapapeles" },
  { "hyprlock", "Sistema", "Bloquear pantalla" },
  { "wlogout", "Sistema", "Menú de apagado" },
  { "hyprctl kill", "Ventanas", "Forzar cierre (clic en ventana)" },
  { "hyprpicker", "Utilidades", "Selector de color" },
  { "hyprshot %-m region", "Capturas", "Capturar una región" },
  { "hyprshot %-m output", "Capturas", "Capturar el monitor" },
  { "hyprshot %-m window", "Capturas", "Capturar una ventana" },
  { "set%-volume.*%+", "Multimedia", "Subir volumen" },
  { "set%-volume.*%-$", "Multimedia", "Bajar volumen" },
  { "set%-mute.*SINK", "Multimedia", "Silenciar" },
  { "set%-mute.*SOURCE", "Multimedia", "Silenciar micrófono" },
  { "playerctl play", "Multimedia", "Reproducir / pausar" },
  { "playerctl next", "Multimedia", "Siguiente pista" },
  { "playerctl previous", "Multimedia", "Pista anterior" },
  { "otifd", "Utilidades", "Recuperar notificación" },
  { "btop", "Sistema", "Monitor del sistema" },
}

local function describe(keys, a, opts)
  if type(a) == "function" then
    if keys:match("Minus") or keys:match("Plus") or keys:match("code:8[26]") then
      local out = keys:match("Minus") or keys:match("code:82")
      return "Utilidades", out and "Alejar zoom" or "Acercar zoom"
    end
    return "Otros", opts.description or "Acción personalizada"
  end
  local d, arg = a.dsp, a.arg
  local t = type(arg) == "table" and arg or {}
  local section, text = "Otros", d
  if d == "exec_cmd" then
    section, text = "Otros", tostring(arg)
    local found = false
    for _, c in ipairs(commands) do
      if arg:match(c[1]) then section, text, found = c[2], c[3], true break end
    end
    if not found then
      local cmd = arg:gsub("^uwsm app %-%- ", "")
      local apps = { [TERMINAL] = "Terminal", [FILE_MANAGER] = "Archivos",
                     [EDITOR] = "Editor", [BROWSER] = "Navegador (" .. BROWSER .. ")",
                     [BROWSER2 or ""] = "Navegador (" .. tostring(BROWSER2) .. ")" }
      text = apps[cmd] or cmd
      if apps[cmd] then section = "Apps" end
    end
  elseif d == "focus" then
    section = "Workspaces y monitores"
    if t.direction then section, text = "Ventanas", "Enfocar " .. dirs[t.direction]
    elseif t.monitor then text = "Ir al " .. monitor(t.monitor)
    else text = "Ir a " .. workspace(t.workspace) end
  elseif d == "window.move" then
    section = "Mover ventanas"
    if t.direction then text = "Mover " .. dirs[t.direction]
    elseif t.monitor then text = "Enviar al " .. monitor(t.monitor)
    else text = "Enviar a " .. workspace(t.workspace) .. (t.follow == false and " (sin seguir)" or "") end
  elseif d == "workspace.toggle_special" then
    section, text = "Workspaces y monitores", "Mostrar workspace especial"
  else
    local w = { ["window.close"] = "Cerrar ventana", ["window.float"] = "Flotante sí/no",
                ["window.fullscreen"] = t.mode == 1 and "Maximizar" or "Pantalla completa",
                ["window.cycle_next"] = "Siguiente ventana", ["window.drag"] = "Arrastrar ventana",
                ["window.resize"] = "Redimensionar ventana", layout = "Cambiar división" }
    if w[d] then section, text = "Ventanas", w[d] end
  end
  return section, opts.description or text
end

for _, b in ipairs(binds) do
  local section, text = describe(b[1], b[2], b[3])
  print(section .. "\t" .. b[1] .. "\t" .. text)
end
