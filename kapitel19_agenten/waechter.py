"""Wächter: hört auf openHAB und meldet sich von selbst, statt auf Fragen zu warten.

Die Auslöser sind feste Regeln. Erst wenn einer zutrifft, wird das (teure, langsame) Modell gefragt.
Aufruf: waechter.py [--roh] [--sekunden 60]
"""

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path

from fastmcp.client.transports import StdioTransport
from openhab import ItemEvents, OpenHABClient
from openhab.SSE import iterSSEEvents

sys.path.insert(0, str(Path(__file__).parents[1] / "kapitel17_chatbot"))
from agent import Agent  # noqa: E402

RUHE = 1800  # Sekunden bis zur nächsten Meldung desselben Items


def zahl(text):
    return float(text.split()[0])


ANLAESSE = {
    "Bad_Feuchte": (
        lambda w: zahl(w) > 75,
        "Die Luftfeuchte im Bad ist auf {} gestiegen.",
    ),
    "Flur_Haustuer_Kontakt": (
        lambda w: w == "OPEN",
        "Die Haustür wurde geöffnet ({}).",
    ),
}


def anlaesse(ende):
    client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
    zuletzt = {}
    for ereignis in iterSSEEvents(ItemEvents(client).ItemStateChangedEvent("*")):
        if time.time() > ende:
            return
        item, wert = ereignis["topic"].split("/")[2], str(ereignis["payload"]["value"])
        if item not in ANLAESSE or time.time() - zuletzt.get(item, 0) < RUHE:
            continue
        trifft, text = ANLAESSE[item]
        try:
            if trifft(wert):
                zuletzt[item] = time.time()
                yield text.format(wert)
        except ValueError:  # NULL, UNDEF
            continue


async def beurteilen(anlass):
    server = StdioTransport(
        "ohmcp",
        ["serve", "--profile", "read", "--tools", "home,history"],
        env=dict(os.environ),
    )
    async with Agent(server) as agent:
        return await agent.fragen(
            f"Meldung aus dem Haus: {anlass} Sieh nach, ob das ungewöhnlich ist, "
            "und schreibe eine Nachricht von höchstens zwei Sätzen."
        )


parser = argparse.ArgumentParser()
parser.add_argument("--roh", action="store_true", help="ohne Sprachmodell")
parser.add_argument("--sekunden", type=float, default=float("inf"))
wahl = parser.parse_args()
for anlass in anlaesse(time.time() + wahl.sekunden):
    print(
        time.strftime("%H:%M:%S"),
        anlass if wahl.roh else asyncio.run(beurteilen(anlass)),
        flush=True,
    )
