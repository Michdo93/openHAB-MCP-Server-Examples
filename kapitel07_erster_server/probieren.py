"""Ein MCP-Client ohne Sprachmodell: zeigt die Werkzeuge und ruft sie auf."""

import asyncio

from fastmcp import Client
from server import mcp


async def main():
    async with Client(mcp) as client:
        for werkzeug in await client.list_tools():
            print(werkzeug.name, "-", werkzeug.description)
            print("   ", werkzeug.input_schema["properties"])
        for name, argumente in [
            ("zustand", {"item": "Bad_Temperatur"}),
            ("schalte", {"item": "Flur_Lampe_Licht", "befehl": "ON"}),
            ("schalte", {"item": "Flur_Lampe_Licht", "befehl": "heller"}),
            ("zustand", {"item": "Badtemperatur"}),
        ]:
            ergebnis = await client.call_tool(name, argumente)
            print(name, argumente, "->", ergebnis.content[0].text)


asyncio.run(main())
