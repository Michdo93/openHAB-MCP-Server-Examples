"""Batterie-Agent: Zahlen rechnet der Server, das Sprachmodell schreibt daraus eine Nachricht.

Ohne Modell (--roh) kommt der Bericht so, wie ihn das Werkzeug liefert. Für cron oder systemd.
"""

import asyncio
import os
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

sys.path.insert(0, str(Path(__file__).parents[1] / "kapitel17_chatbot"))
from agent import Agent  # noqa: E402

AUFTRAG = (
    "Rufe battery_report auf. Schreibe eine Einkaufs- und Wechselliste in höchstens vier Sätzen: "
    "zuerst, was sofort zu tun ist, dann, was in den nächsten 14 Tagen ansteht. "
    "Wenn nichts ansteht, antworte nur: Alles in Ordnung."
)


async def main():
    # Nur lesen: Ein Agent, der allein läuft, braucht keine Schaltrechte
    server = StdioTransport(
        "ohmcp",
        ["serve", "--profile", "read", "--tools", "history"],
        env=dict(os.environ),
    )
    if "--roh" in sys.argv:
        async with Client(server) as client:
            print((await client.call_tool("battery_report", {})).content[0].text)
        return
    async with Agent(server) as agent:
        print(await agent.fragen(AUFTRAG))


asyncio.run(main())
