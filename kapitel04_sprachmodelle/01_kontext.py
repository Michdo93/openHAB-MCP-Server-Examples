"""Was kostet eine Antwort? Dieselbe Frage, drei Wege, grob in Token umgerechnet.

Ein Token entspricht in englischem Text etwa vier Zeichen, in deutschem und in JSON eher weniger.
Für den Vergleich genügt die Faustregel.
"""

import json
import os

from openhab import Items, OpenHABClient

client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
alle = Items(client).getItems(metadata=".*")
lichter = [i for i in alle if "Light" in i["tags"]]

wege = {
    "alle Items als JSON": json.dumps(alle, ensure_ascii=False),
    "nur Lichter als JSON": json.dumps(lichter, ensure_ascii=False),
    "nur Lichter, eine Zeile je Item": "\n".join(
        f"{i['name']} | {i['type']} | {i['state']}" for i in lichter
    ),
}
print(f"{len(alle)} Items, davon {len(lichter)} Lichter")
for weg, text in wege.items():
    print(f"{weg:<33}{len(text):>7} Zeichen  ~{len(text) // 4:>5} Token")
