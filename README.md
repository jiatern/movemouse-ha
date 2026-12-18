# Home Assistant Integration

This is a Home Assistant integration that talks to env_gui.py's JSON API (/api/state, /api/config, /api/meet/start, /api/meet/end, /api/status).

    In HACS → ⋮ → Custom repositories, add https://github.com/jiatern/movemouse-ha (type: Integration) and download MoveMouse. Alternatively, copy custom_components/movemouse into HA's config/custom_components/.
    Restart Home Assistant → Settings → Devices & services → Add integration → MoveMouse → enter the Ubuntu machine's IP and port 5050.

Entities (polled every 30s): Idle time, Teams status, and Teams call status sensors; Start Meet Now and End Call buttons; a Master Enable switch; and a Set Teams status select. The device's Configuration card adds per-day Active switches, Start/End time, and Check interval / Idle pause numbers.

    The API has no authentication (same as the web UI). Keep port 5050 on your LAN.
