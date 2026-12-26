"""Schaut sich den MCP-Server an, den openHAB selbst mitbringt (Add-on misc-mcp)."""

import asyncio
import json
import os

from fastmcp import Client
from fastmcp.client.auth import BearerAuth


async def main():
    adresse = os.environ["OPENHAB_URL"] + "/mcp"
    async with Client(adresse, auth=BearerAuth(os.environ["OPENHAB_TOKEN"])) as client:
        gesamt = 0
        for werkzeug in await client.list_tools():
            groesse = len(
                json.dumps(werkzeug.model_dump(mode="json", exclude_none=True))
            )
            gesamt += groesse
            print(f"{werkzeug.name:<20}{groesse:>6} Zeichen")
        print(f"{'zusammen':<20}{gesamt:>6} Zeichen, ~{gesamt // 4} Token")
        ergebnis = await client.call_tool(
            "set_item",
            {"action": "command", "itemName": "Flur_Schloss_Riegel", "value": "OFF"},
        )
        print(ergebnis.content[0].text[:400])


asyncio.run(main())
