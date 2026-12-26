"""Warum läuft der Lüfter nicht? Ein Item wird umbenannt, eine Regel bleibt zurück."""

import asyncio
import os

from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult
from fastmcp.client.transports import StdioTransport

ITEMS = """
Number:Dimensionless Keller_Feuchte "Kellerfeuchte" (gHaus) ["Measurement", "Humidity"]
Switch Keller_Luefter "Kellerlüfter" (gHaus) ["Switch"]
"""


async def ja(nachricht, *_):
    print("(Rückfrage bestätigt:", nachricht.splitlines()[0] + ")\n")
    return ElicitResult(action="accept", content={"allow": True})


async def main():
    server = StdioTransport(
        "ohmcp", ["serve", "--profile", "admin"], env=dict(os.environ)
    )
    async with Client(server, elicitation_handler=ja) as client:

        async def rufe(werkzeug, **argumente):
            ergebnis = await client.call_tool(werkzeug, argumente, raise_on_error=False)
            print(f"# {werkzeug}\n{ergebnis.content[0].text}\n")

        await rufe("apply_config", format="items", text=ITEMS)
        await rufe(
            "save_rule",
            name="Keller trocken halten",
            language="javascript",
            triggers=["Item Keller_Feuchte changed"],
            script="if (items.Keller_Feuchte.numericState > 65) items.Keller_Luefter.sendCommand('ON');",
        )
        # Jemand räumt auf: aus Keller_Feuchte wird Keller_Luftfeuchte
        await rufe(
            "apply_config",
            format="items",
            text='Number:Dimensionless Keller_Luftfeuchte "Kellerfeuchte" (gHaus) ["Measurement", "Humidity"]',
        )
        await rufe("delete_item", name="Keller_Feuchte")
        await rufe("explain_item", name="Keller_Luefter")
        await rufe("diagnose_system", areas=["rules"])


asyncio.run(main())
