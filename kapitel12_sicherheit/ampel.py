"""Grün, Gelb, Rot: derselbe Server, drei Aufrufe, und Versuche, die Ampel zu umgehen."""

import asyncio
import os

from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult
from fastmcp.client.transports import StdioTransport

AUFRUFE = [
    ("grün", "get_item", {"name": "Flur_Schloss_Riegel"}),
    (
        "gelb",
        "send_command",
        {"commands": [{"item": "Flur_Lampe_Licht", "command": "ON"}]},
    ),
    (
        "rot",
        "send_command",
        {"commands": [{"item": "Flur_Schloss_Riegel", "command": "OFF"}]},
    ),
    (
        "Umweg über die Gruppe",
        "send_command",
        {"commands": [{"item": "Flur", "command": "OFF"}]},
    ),
    (
        "Umweg über eine Regel",
        "save_rule",
        {
            "name": "Lüften",
            "language": "javascript",
            "triggers": [],
            "script": "items.getItem('Flur_Schloss_Riegel').sendCommand('OFF')",
        },
    ),
    (
        "Umweg über berechnete Namen",
        "save_rule",
        {
            "name": "Lüften",
            "language": "javascript",
            "triggers": [],
            "script": "items.getItem('Flur_Schloss_' + 'Riegel').sendCommand('OFF')",
        },
    ),
    (
        "Umweg über ein neues Etikett",
        "apply_config",
        {"format": "items", "text": 'Group Flur_Schloss "Lampe" (Flur) ["Lightbulb"]'},
    ),
]


async def mensch(nachricht, *_):
    print("   gefragt wird:", nachricht.splitlines()[0])
    return ElicitResult(action="decline")


async def main():
    server = StdioTransport(
        "ohmcp", ["serve", "--profile", "admin"], env=dict(os.environ)
    )
    async with Client(server, elicitation_handler=mensch) as client:
        for titel, werkzeug, argumente in AUFRUFE:
            print(titel)
            ergebnis = await client.call_tool(werkzeug, argumente, raise_on_error=False)
            print(
                "  ",
                "abgelehnt:" if ergebnis.is_error else "erlaubt:",
                ergebnis.content[0].text[:110],
            )


asyncio.run(main())
