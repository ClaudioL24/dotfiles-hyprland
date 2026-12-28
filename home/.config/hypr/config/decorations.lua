-- Look and feel configuration

hl.config({
	general = {
		gaps_in = 3,
		gaps_out = 7,
		border_size = 2,
		extend_border_grab_area = 10,
		resize_on_border = true,
		col = {
			active_border = "rgba(e8e8e8ff)",
			inactive_border = "rgba(2a2a2aff)",
		},
	},
	group = {
		col = {
			border_active = "rgba(e8e8e8ff)",
			border_inactive = "rgba(2a2a2aff)",
			border_locked_active = "rgba(707070ff)",
			border_locked_inactive = "rgba(2a2a2aff)",
		},
		groupbar = {
			col = {
				active = "rgba(e8e8e8ff)",
				inactive = "rgba(2a2a2aff)",
				locked_active = "rgba(707070ff)",
				locked_inactive = "rgba(2a2a2aff)",
			},
		},
	},
	decoration = {
		dim_special = 0.3,
		rounding = 0,
		active_opacity = 0.95,
		inactive_opacity = 0.85,
		fullscreen_opacity = 1,
		blur = {
			size = 5,
			passes = 2,
			special = true,
		},
	},
})
