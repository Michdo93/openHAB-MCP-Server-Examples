"""Zuhören statt fragen: Zustandsänderungen per Server-Sent Events."""

import os
import threading
import time

from openhab import ItemEvents, Items, OpenHABClient
from openhab.SSE import iterSSEEvents

client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])


def schalten():
    time.sleep(1)
    for befehl in ("40", "0"):
        Items(client).sendCommand("Wohnzimmer_Decke_Licht", befehl)
        time.sleep(0.5)


threading.Thread(target=schalten).start()
strom = ItemEvents(client).ItemStateChangedEvent("Wohnzimmer_*")
for nummer, ereignis in enumerate(iterSSEEvents(strom), start=1):
    wert = ereignis["payload"]
    print(ereignis["topic"].split("/")[2], wert["oldValue"], "->", wert["value"])
    if nummer == 2:
        break
