-- Auto-start config
-- if you dont use UWSM add your auto start programs here, otherwise use XDG autostart https://wiki.archlinux.org/title/XDG_Autostart

hl.on("hyprland.start", function()
	hl.exec_cmd("dbus-update-activation-environment --systemd --all")
	hl.exec_cmd("hyprctl setcursor Bibata-Gem 24")
	hl.exec_cmd("waybar")
	hl.exec_cmd(os.getenv("HOME") .. "/.config/hypr/bateria-mouse.sh")
	hl.exec_cmd("python3 ~/.config/notifd/notifd.py")
	hl.exec_cmd("hyprsunset")
	hl.exec_cmd("wl-paste --watch cliphist store")
end)
