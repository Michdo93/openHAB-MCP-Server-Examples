"""Dasselbe mit python-openhab-rest-client: Klassen statt Pfade."""

import os

from openhab import Items, OpenHABClient, Rules, Things

client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
items = Items(client)

print(items.getItemState("Flur_Lampe_Licht"))
print(items.sendCommand("Flur_Lampe_Licht", "OFF"))
print(items.getItem("Gibt_es_nicht"))  # kein Absturz, sondern ein Wörterbuch

print(len(items.getItems()), "Items")
for regel in Rules(client).getRules(summary=True):
    print("Regel:", regel["name"], regel["status"]["status"])
print("Things:", [t["UID"] for t in Things(client).getThings(summary=True)])
