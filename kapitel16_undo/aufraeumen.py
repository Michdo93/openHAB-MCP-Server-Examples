"""Alles auf Anfang: nimmt jede Änderung des Servers zurück und prüft das Ergebnis."""

import asyncio
import os

from fastmcp import Client
from fastmcp.client.transports import StdioTransport


async def main():
    server = StdioTransport(
        "ohmcp", ["serve", "--profile", "admin"], env=dict(os.environ)
    )
    async with Client(server) as client:

        async def rufe(werkzeug, **argumente):
            ergebnis = await client.call_tool(werkzeug, argumente, raise_on_error=False)
            print(f"# {werkzeug}\n{ergebnis.content[0].text}\n")
            return ergebnis.content[0].text

        liste = await rufe("list_changes", limit=200)
        offen = [
            z.split(" |")[0]
            for z in liste.splitlines()
            if z.startswith("c") and "undone" not in z
        ]
        if offen:
            await rufe("undo_change", change=f"{offen[0]}-{offen[-1]}")
        await rufe("audit_model")
        await rufe("diagnose_system")


asyncio.run(main())
