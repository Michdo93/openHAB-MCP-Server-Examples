"""Eine Regel, drei Sprachen: absichtlich falsch, dann richtig, dann mit Beweis."""

import asyncio
import os

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

AUSLOESER = ["Item Flur_Melder_Bewegung changed to ON"]
FASSUNGEN = {
    "javascript": (
        "if (items.Flur_Licht.state !== 'ON') items.Flur_Licht.sendCommand('ON');",
        "items.Flur_Lampe_Licht.sendCommandIfDifferent('ON');",
    ),
    "python": (
        "from openhab import Registry\nRegistry.getItem('Flur_Lampe_Licht').sendCommand('ON'",
        "from openhab import Registry\nRegistry.getItem('Flur_Lampe_Licht').sendCommandIfDifferent('ON')",
    ),
    "dsl": (
        "if (Flur_Lampe_Licht.state != ON { Flur_Lampe_Licht.sendCommand(ON) }",
        "if (Flur_Lampe_Licht.state != ON) { Flur_Lampe_Licht.sendCommand(ON) }",
    ),
}


async def main():
    server = StdioTransport(
        "ohmcp", ["serve", "--profile", "admin"], env=dict(os.environ)
    )
    async with Client(server) as client:

        async def rufe(werkzeug, **argumente):
            ergebnis = await client.call_tool(werkzeug, argumente, raise_on_error=False)
            print(f"{werkzeug}: {ergebnis.content[0].text}")
            return ergebnis.content[0].text

        for sprache, (falsch, richtig) in FASSUNGEN.items():
            print(f"\n=== {sprache}")
            regel = {
                "name": f"Flurlicht {sprache}",
                "language": sprache,
                "triggers": AUSLOESER,
            }
            await rufe("save_rule", **regel, script=falsch)
            uid = (await rufe("save_rule", **regel, script=richtig)).split()[0]
            await rufe(
                "send_command",
                commands=[{"item": "Flur_Lampe_Licht", "command": "OFF"}],
            )
            await rufe(
                "run_rule",
                uid=uid,
                expect=[{"item": "Flur_Lampe_Licht", "state": "ON"}],
            )
            await rufe("enable_rule", uid=uid, enabled=False)


asyncio.run(main())
