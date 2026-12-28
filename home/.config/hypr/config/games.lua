-- Reglas propias de juegos
-- Arknights: launcher en ventana flotante
hl.window_rule({
	name = "arknights-launcher",
	match = {
		class = "^steam_app_2625954567$",
		initial_title = "^Arknights_EN_Gamelauncher$",
	},
	float = true,
	fullscreen_state = 0,
	center = true,
	size = { 1300, 754 },
})

-- Cierra el launcher cuando se abre el juego
hl.on("window.open", function(w)
	if w.class ~= "steam_app_2625954567" or w.initial_title ~= "Arknights" then
		return
	end
	for _, v in ipairs(hl.get_windows()) do
		if v.class == w.class and v.initial_title == "Arknights_EN_Gamelauncher" then
			hl.dispatch(hl.dsp.window.close({ window = v }))
		end
	end
end)

-- Ocultar la ventanita de bandeja de Wine (Arknights)
hl.window_rule({
	name = "arknights-wine-tray",
	match = {
		class = "^steam_app_2625954567$",
		initial_title = "^$",
	},
	workspace = "special:wine silent",
	no_initial_focus = true,
})

-- Juegos maximizados al abrir (prueba)
hl.window_rule({
	name = "juegos-maximizados",
	match = {
		class = "^steam_app.*$",
		title = "^(.+)$",
		initial_title = "negative:^(.*[Ll]auncher.*)$",
	},
	maximize = true,
})
