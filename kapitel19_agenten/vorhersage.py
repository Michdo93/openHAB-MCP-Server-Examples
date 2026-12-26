"""Vorhersage nachgerechnet: Wie gut trifft das übliche Tagesprofil den tatsächlichen Verlauf?

Gelernt wird aus allen Tagen außer den letzten drei, geprüft wird an diesen drei Tagen.
"""

import os
from dataclasses import replace
from datetime import datetime, timedelta

from openhab_mcp_suite.config import from_env
from openhab_mcp_suite.forecast import hourly_profile
from openhab_mcp_suite.registry import Services
from openhab_mcp_suite.tools.history import series

s = Services(replace(from_env(os.environ), profile="read"))
grenze = datetime.now().replace(minute=0, second=0, microsecond=0) - timedelta(days=3)
for item in ("Wohnzimmer_Temperatur", "Bad_Feuchte", "Wohnzimmer_Stehlampe_Licht"):
    punkte = series(s, item, grenze - timedelta(days=25))
    lernen = [p for p in punkte if p[0] < grenze]
    pruefen = [p for p in punkte if grenze <= p[0] <= datetime.now()]
    profil = {
        z: (mittel, tief, hoch)
        for z, mittel, tief, hoch, _ in hourly_profile(
            lernen, [z.replace(minute=0, second=0, microsecond=0) for z, _ in pruefen]
        )
    }
    paare = [
        (wert, *profil[z.replace(minute=0, second=0, microsecond=0)])
        for z, wert in pruefen
    ]
    fehler = sum(abs(w - m) for w, m, _, _ in paare) / len(paare)
    letzter = sum(abs(w - lernen[-1][1]) for w, *_ in paare) / len(paare)
    drin = sum(t <= w <= h for w, _, t, h in paare) / len(paare)
    print(
        f"{item:<28} Fehler {fehler:5.2f}   ohne Modell {letzter:5.2f}   im Band {drin:4.0%}"
    )
s.hub.close()
