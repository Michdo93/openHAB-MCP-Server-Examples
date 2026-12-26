# Claude Code: Server für alle eigenen Projekte eintragen und prüfen
claude mcp add openhab --scope user \
  -e OPENHAB_URL=http://localhost:8080 -e OPENHAB_TOKEN=oh.mcp.xxxxxxxx \
  -- ohmcp serve --profile admin
claude mcp list
