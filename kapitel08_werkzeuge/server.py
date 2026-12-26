"""Zweite Fassung des Servers: Werkzeuge, mit denen ein Sprachmodell zurechtkommt."""

import os
import time
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from openhab import Items, OpenHABClient
from pydantic import Field

mcp = FastMCP(
    "Mein openHAB",
    instructions=(
        "Steuert ein Smart Home. Suche Items zuerst mit suche_items, rate keine Namen. "
        "Melde einen Befehl erst dann als erledigt, wenn sich der Zustand geändert hat."
    ),
)
client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
items = Items(client)


def pruefe(antwort):
    """Die Bibliothek meldet Fehler als {"error": ...}. Für das Modell muss es ein Fehler sein."""
    if isinstance(antwort, dict) and "error" in antwort:
        raise ToolError(f"openHAB meldet: {antwort['error']}")
    return antwort


@mcp.tool(annotations={"readOnlyHint": True})
def suche_items(
    text: Annotated[
        str, Field(description="Teil von Name oder Beschriftung, z. B. Bad oder Licht")
    ],
    hoechstens: Annotated[int, Field(ge=1, le=50)] = 15,
) -> str:
    """Findet Items. Je Zeile: Name | Typ | Zustand | Beschriftung."""
    treffer = [
        f"{i['name']} | {i['type']} | {i['state']} | {i.get('label', '')}"
        for i in pruefe(items.getItems())
        if text.lower() in f"{i['name']} {i.get('label')}".lower()
    ]
    if not treffer:
        return "Nichts gefunden. Versuche einen kürzeren Suchtext, etwa nur den Raum."
    mehr = len(treffer) - hoechstens
    return "\n".join(treffer[:hoechstens]) + (
        f"\n… und {mehr} weitere" if mehr > 0 else ""
    )


@mcp.tool
def schalte(
    item: Annotated[str, Field(description="Genauer Name aus suche_items")],
    befehl: Annotated[
        str, Field(description="ON, OFF, 0-100, UP, DOWN, STOP oder ein Wert wie 21.5")
    ],
) -> str:
    """Sendet einen Befehl und nennt den Zustand vorher und nachher."""
    art = pruefe(items.getItem(item))["type"].split(":")[0]
    if art == "Contact":
        raise ToolError(f"{item} ist ein Sensor und lässt sich nicht schalten.")
    vorher = items.getItemState(item)
    pruefe(items.sendCommand(item, befehl))
    time.sleep(0.5)  # openHAB verarbeitet Befehle asynchron
    nachher = items.getItemState(item)
    return f"{item}: {vorher} -> {nachher}" + (
        " (unverändert)" if vorher == nachher else ""
    )


if __name__ == "__main__":
    mcp.run()
