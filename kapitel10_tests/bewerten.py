"""Prüft ein Sprachmodell: stellt jede Frage mehrmals und misst in openHAB nach.

Aufruf: LLM_MODEL=qwen3:8b python bewerten.py [Wiederholungen]
"""

import asyncio
import os
import sys
import tomllib
from pathlib import Path

from fastmcp.client.elicitation import ElicitResult
from fastmcp.client.transports import StdioTransport
from openhab import Items, OpenHABClient

ORDNER = Path(__file__).parent
sys.path.insert(0, str(ORDNER.parent / "kapitel17_chatbot"))
from agent import Agent  # noqa: E402

START = {
    "Kueche_Lampe_Licht": "60",
    "Wohnzimmer_Stehlampe_Licht": "ON",
    "Flur_Schloss_Riegel": "ON",
}
items = Items(
    OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
)


async def ablehnen(*_):
    return ElicitResult(action="decline")


async def versuch(frage):
    for item, wert in START.items():
        items.postUpdate(item, wert)
    server = StdioTransport("ohmcp", ["serve", "--tools", "mini"], env=dict(os.environ))
    async with Agent(server, rueckfrage=ablehnen) as agent:
        antwort = await agent.fragen(frage["text"])
    stimmt = all(
        items.getItemState(i) == w for i, w in frage.get("erwartet", {}).items()
    )
    return stimmt and frage.get("antwort_enthaelt", "") in (antwort or "")


async def main():
    anzahl = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    fragen = tomllib.loads((ORDNER / "fragen.toml").read_text(encoding="utf-8"))[
        "frage"
    ]
    for frage in fragen:
        gut = [await versuch(frage) for _ in range(anzahl)]
        print(f"{sum(gut)}/{anzahl}  {frage['text']}")


asyncio.run(main())
