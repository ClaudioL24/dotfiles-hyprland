hl.workspace_rule({ workspace = "1", monitor = MONITOR1, default = true })
hl.workspace_rule({ workspace = "2", monitor = MONITOR2, default = true })

-- Cada juego va al primer espacio vacío y luego entra en mosaico
hl.on("window.open", function(w)
	if not w.class:match("^steam_app") then
		return
	end
	if w.initial_title == "" or w.initial_title:lower():match("launcher") then
		return
	end
	-- Ventanas de noticias de Endfield: se quedan en el espacio actual
	if w.initial_title == "UIPlatform" or w.title == "UIPlatform" then
		return
	end
	hl.dispatch(hl.dsp.window.move({ workspace = "emptym", window = w }))
end)
