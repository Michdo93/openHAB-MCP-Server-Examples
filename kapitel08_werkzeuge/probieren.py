"""Dieselben Fehler wie in Kapitel 7, diesmal mit Antworten, die weiterhelfen."""

import asyncio

from fastmcp import Client
from server import mcp


async def main():
    async with Client(mcp) as client:
        for name, argumente in [
            ("suche_items", {"text": "bad"}),
            ("schalte", {"item": "Kueche_Lampe_Licht", "befehl": "35"}),
            ("schalte", {"item": "Kueche_Lampe_Licht", "befehl": "heller"}),
            ("schalte", {"item": "Kuechenlicht", "befehl": "ON"}),
            ("schalte", {"item": "Flur_Haustuer_Kontakt", "befehl": "OPEN"}),
        ]:
            ergebnis = await client.call_tool(name, argumente, raise_on_error=False)
            print(f"{name} {argumente}")
            print(
                "  FEHLER" if ergebnis.is_error else "  ok",
                ergebnis.content[0].text.replace("\n", "\n     "),
            )


asyncio.run(main())
