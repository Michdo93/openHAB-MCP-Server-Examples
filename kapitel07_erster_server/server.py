"""Der erste MCP-Server für openHAB: zwei Werkzeuge."""

import os

from fastmcp import FastMCP
from openhab import Items, OpenHABClient

mcp = FastMCP("Mein openHAB")
client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
items = Items(client)


@mcp.tool
def zustand(item: str) -> str:
    """Liest den aktuellen Zustand eines openHAB-Items, z. B. Bad_Temperatur."""
    return str(items.getItemState(item))


@mcp.tool
def schalte(item: str, befehl: str) -> str:
    """Sendet einen Befehl an ein openHAB-Item, z. B. ON, OFF oder 50."""
    return str(items.sendCommand(item, befehl))


if __name__ == "__main__":
    mcp.run()
