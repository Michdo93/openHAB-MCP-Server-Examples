"""Füllt das Übungshaus mit Startwerten und einem künstlichen Verlauf der letzten 28 Tage.

Temperaturen folgen dem Tag, die Stehlampe einer Gewohnheit, Batterien entladen sich,
der Strompreis liegt auch für die kommenden 24 Stunden vor. Gleicher Startwert, gleicher Verlauf.
"""

import math
import os
import random
from datetime import datetime, timedelta

from openhab import Items, OpenHABClient, Persistence

client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
items, persistence = Items(client), Persistence(client)
zufall = random.Random(2026)
jetzt = datetime.now().replace(minute=0, second=0, microsecond=0)
start = jetzt - timedelta(days=28)


def speichern(item, zeit, wert):
    zeit = zeit.astimezone().isoformat(timespec="seconds")
    antwort = persistence.storeItemData(item, zeit, str(wert), serviceID="inmemory")
    if isinstance(antwort, dict) and "error" in antwort:
        raise SystemExit(f"{item}: {antwort['error']}")


for stunde in range(28 * 24 + 1):
    zeit = start + timedelta(hours=stunde)
    tag = math.cos((zeit.hour - 16) / 24 * 2 * math.pi)
    for item, mittel, hub in (
        ("Wohnzimmer_Temperatur", 20.8, 1.2),
        ("Kueche_Temperatur", 20.2, 1.0),
        ("Bad_Temperatur", 21.5, 0.8),
        ("Schlafzimmer_Temperatur", 17.8, 0.7),
    ):
        speichern(item, zeit, f"{mittel + hub * tag + zufall.gauss(0, 0.15):.1f} °C")
    dusche = zeit.hour in (6, 7) or zeit.hour == 21 and zeit.weekday() >= 5
    speichern(
        "Bad_Feuchte", zeit, f"{(74 if dusche else 52) + zufall.gauss(0, 2):.0f} %"
    )
    abend = 18 <= zeit.hour < (23 if zeit.weekday() < 5 else 24)
    an = abend and zufall.random() < 0.9 or not abend and zufall.random() < 0.03
    speichern("Wohnzimmer_Stehlampe_Licht", zeit, "ON" if an else "OFF")
    if zeit.hour == 12:
        tage = (zeit - start).days
        speichern(
            "Flur_Melder_Batterie",
            zeit,
            f"{52 - 1.1 * tage + zufall.gauss(0, 0.4):.0f} %",
        )
        speichern(
            "Wohnzimmer_Fenster_Batterie",
            zeit,
            f"{91 - 0.15 * tage + zufall.gauss(0, 0.3):.0f} %",
        )

for stunde in range(-24, 25):
    zeit = jetzt + timedelta(hours=stunde)
    preis = (
        0.29
        + 0.07 * math.cos((zeit.hour - 19) / 12 * math.pi)
        - 0.05 * (1 <= zeit.hour <= 5)
    )
    speichern("Strompreis", zeit, f"{preis:.3f}")

for item, wert in {
    "Wohnzimmer_Decke_Licht": "0",
    "Wohnzimmer_Stehlampe_Licht": "ON",
    "Wohnzimmer_Rollo_Position": "0",
    "Wohnzimmer_Fenster_Kontakt": "CLOSED",
    "Wohnzimmer_Temperatur": "21.4 °C",
    "Wohnzimmer_Heizung_Soll": "21 °C",
    "Wohnzimmer_Fenster_Batterie": "87 %",
    "Kueche_Lampe_Licht": "60",
    "Kueche_Temperatur": "20.6 °C",
    "Flur_Lampe_Licht": "OFF",
    "Flur_Melder_Bewegung": "OFF",
    "Flur_Melder_Batterie": "21 %",
    "Flur_Haustuer_Kontakt": "CLOSED",
    "Flur_Schloss_Riegel": "ON",
    "Garage_Tor_Antrieb": "100",
    "Bad_Luefter_Schalter": "OFF",
    "Bad_Feuchte": "54 %",
    "Bad_Temperatur": "22.1 °C",
    "Schlafzimmer_Temperatur": "17.6 °C",
    "Schlafzimmer_Batterie_Leer": "ON",
    "Wetter_Meldung": "Leichter Schneefall am Abend",
}.items():
    items.postUpdate(item, wert)
print(
    "Übungshaus gefüllt:", start.strftime("%d.%m."), "bis", jetzt.strftime("%d.%m.%Y")
)
