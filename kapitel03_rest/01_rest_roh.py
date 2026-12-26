"""Die openHAB REST API ohne Hilfsmittel: lesen, schalten, wieder lesen."""

import os

import requests

URL = os.environ["OPENHAB_URL"] + "/rest"
KOPF = {"Authorization": "Bearer " + os.environ["OPENHAB_TOKEN"]}


def zustand(item):
    antwort = requests.get(f"{URL}/items/{item}/state", headers=KOPF, timeout=10)
    antwort.raise_for_status()
    return antwort.text


print("vorher: ", zustand("Flur_Lampe_Licht"))
antwort = requests.post(
    f"{URL}/items/Flur_Lampe_Licht",
    data="ON",
    headers={**KOPF, "Content-Type": "text/plain"},
    timeout=10,
)
print("POST:   ", antwort.status_code, antwort.reason)
print("nachher:", zustand("Flur_Lampe_Licht"))

antwort = requests.get(f"{URL}/items/Gibt_es_nicht", headers=KOPF, timeout=10)
print("Fehler: ", antwort.status_code, antwort.reason)
