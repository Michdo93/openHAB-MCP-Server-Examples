"""Tool Calling von Hand: Das Modell wünscht sich einen Aufruf, das Programm führt ihn aus.

Braucht einen Dienst mit OpenAI-kompatibler Schnittstelle, etwa Ollama:
    ollama pull qwen3:8b
"""

import json
import os

import requests
from openhab import Items, OpenHABClient

DIENST = os.environ.get("LLM_URL", "http://localhost:11434/v1") + "/chat/completions"
MODELL = os.environ.get("LLM_MODEL", "qwen3:8b")
items = Items(
    OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
)

werkzeug = {
    "type": "function",
    "function": {
        "name": "zustand",
        "description": "Liest den aktuellen Zustand eines openHAB-Items.",
        "parameters": {
            "type": "object",
            "properties": {
                "item": {"type": "string", "description": "z. B. Bad_Temperatur"}
            },
            "required": ["item"],
        },
    },
}
verlauf = [
    {
        "role": "user",
        "content": "Wie warm ist es im Bad? Das Item heißt Bad_Temperatur.",
    }
]


def fragen():
    kopf = {"Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "ollama")}
    daten = {"model": MODELL, "messages": verlauf, "tools": [werkzeug]}
    antwort = requests.post(DIENST, json=daten, headers=kopf, timeout=300)
    antwort.raise_for_status()
    return antwort.json()["choices"][0]["message"]


nachricht = fragen()
for aufruf in nachricht.get("tool_calls") or []:
    argumente = json.loads(aufruf["function"]["arguments"])
    print("Das Modell möchte:", aufruf["function"]["name"], argumente)
    ergebnis = items.getItemState(
        argumente["item"]
    )  # ausgeführt wird hier, nicht im Modell
    print("openHAB sagt:     ", ergebnis)
    verlauf += [
        nachricht,
        {"role": "tool", "tool_call_id": aufruf["id"], "content": str(ergebnis)},
    ]
    nachricht = fragen()
print("Antwort:          ", nachricht["content"])
