"""Chatbot für das Terminal. Startet den MCP-Server selbst, per stdio.

Aufruf: python chat.py [mini|auto]      Kleine lokale Modelle: mini
"""

import asyncio
import os
import sys

from agent import Agent
from fastmcp.client.transports import StdioTransport


async def main():
    umfang = sys.argv[1] if len(sys.argv) > 1 else "mini"
    server = StdioTransport(
        "ohmcp",
        ["serve", "--profile", "control", "--tools", umfang],
        env=dict(os.environ),
    )
    async with Agent(server) as agent:
        print(
            f"{len(agent.werkzeuge)} Werkzeuge, Modell {agent.modell}. Leere Zeile beendet."
        )
        while text := (await asyncio.to_thread(input, "\nSie: ")).strip():
            print("Haus:", await agent.fragen(text))


asyncio.run(main())
