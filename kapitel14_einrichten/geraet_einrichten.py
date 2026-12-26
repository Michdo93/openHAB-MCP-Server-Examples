"""Machbarkeitsbeweis: Vom nackten System zum fertigen Gerät, nur mit MCP-Aufrufen.

Hier steht die Reihenfolge fest. Ein Assistent findet sie selbst, mit denselben Werkzeugen.
"""

import asyncio
import os
import sys

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

RAUM = """
Group Arbeitszimmer             "Arbeitszimmer"       (gOG)                 ["Office"]
Group Arbeitszimmer_Lampe       "Schreibtischlampe"   (Arbeitszimmer)       ["Lamp"]
Dimmer Arbeitszimmer_Lampe_Licht "Licht [%d %%]"      (Arbeitszimmer_Lampe) ["Control", "Light"] {synonyms="Arbeitslicht"}
"""
SCHRITTE = [
    ("search_addons", {"query": "ntp"}),
    ("install_addon", {"addon": "binding-ntp"}),
    ("check_config", {"format": "items", "text": RAUM}),
    ("apply_config", {"format": "items", "text": RAUM}),
    ("discover_devices", {"binding": "ntp", "seconds": 5}),
    ("add_thing", {"uid": "ntp:ntp:local", "label": "Zeitserver"}),
    (
        "equip_thing",
        {
            "uid": "ntp:ntp:local",
            "room": "Arbeitszimmer",
            "name": "Arbeitszimmer_Uhr",
            "label": "Uhr",
            "equipment": "WebService",
            "channels": ["dateTime"],
        },
    ),
    (
        "build_sitemap",
        {"name": "arbeitszimmer", "label": "Arbeitszimmer", "room": "Arbeitszimmer"},
    ),
    (
        "build_page",
        {"name": "arbeitszimmer", "label": "Arbeitszimmer", "room": "Arbeitszimmer"},
    ),
    ("export_config", {"kind": "sitemaps", "names": ["arbeitszimmer"]}),
    ("list_changes", {}),
]


async def main():
    server = StdioTransport(
        "ohmcp", ["serve", "--profile", "admin"], env=dict(os.environ)
    )
    async with Client(server) as client:
        for werkzeug, argumente in SCHRITTE:
            ergebnis = await client.call_tool(werkzeug, argumente, raise_on_error=False)
            print(f"# {werkzeug}\n{ergebnis.content[0].text}\n")
            if ergebnis.is_error:
                sys.exit("Abgebrochen.")


asyncio.run(main())
