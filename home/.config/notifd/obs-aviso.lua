obs = obslua

local function on_event(event)
    if event == obs.OBS_FRONTEND_EVENT_RECORDING_STOPPED then
        local path = obs.obs_frontend_get_last_recording()
        local quoted = "'" .. (path:gsub("'", "'\\''")) .. "'"
        os.execute("notify-send -a OBS 'Grabación guardada' " .. quoted)
    end
end

function script_description()
    return "Envía una notificación al terminar una grabación."
end

function script_load(settings)
    obs.obs_frontend_add_event_callback(on_event)
end
