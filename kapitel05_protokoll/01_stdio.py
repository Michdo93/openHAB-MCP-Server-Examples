"""MCP mitlesen: startet den Server aus Kapitel 7 und spricht mit ihm in rohem JSON."""

import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).parents[1] / "kapitel07_erster_server" / "server.py"
prozess = subprocess.Popen(
    [sys.executable, str(SERVER)],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.DEVNULL,
    text=True,
    encoding="utf-8",
)
UMSCHLAG = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientInfo": {"name": "mitleser", "version": "1.0"},
    "io.modelcontextprotocol/clientCapabilities": {},
}


def senden(nummer, methode, **parameter):
    anfrage = {
        "jsonrpc": "2.0",
        "id": nummer,
        "method": methode,
        "params": {**parameter, "_meta": UMSCHLAG},
    }
    prozess.stdin.write(json.dumps(anfrage) + "\n")
    prozess.stdin.flush()
    antwort = json.loads(prozess.stdout.readline())
    print(f"--> {methode} {parameter or ''}")
    print(
        "<--",
        json.dumps(
            antwort.get("result", antwort.get("error")), indent=2, ensure_ascii=False
        ),
    )


senden(1, "server/discover")
senden(2, "tools/call", name="zustand", arguments={"item": "Bad_Temperatur"})
senden(3, "tools/call", name="gibtsnicht", arguments={})
prozess.terminate()
