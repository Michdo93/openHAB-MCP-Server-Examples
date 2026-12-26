# openHAB & MCP-Server – Beispiele zum Buch

Begleit-Repository zum Buch **„openHAB & MCP-Server – Architektur, Entwicklung und Testing: Mit Python eigene KI-Schnittstellen für ein selbstkonfigurierendes Smart Home bauen“** von Michael Christian Dörflinger.

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-Michdo93-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/Michdo93)

Der große Server aus Teil III liegt in einem eigenen Repository: [github.com/Michdo93/openhab-mcp-suite](https://github.com/Michdo93/openhab-mcp-suite).

## Voraussetzungen

- Python 3.11 oder neuer
- ein **Test-openHAB 5**, nicht das System, das Ihr Haus steuert
- API-Token eines Administrators (Main UI, Profil, API-Tokens)
- Add-ons JavaScript Scripting, Python Scripting und In Memory Persistence, für Kapitel 6 zusätzlich openHAB MCP Server
- für die Kapitel 4 (zweites Beispiel), 10 (`bewerten.py`), 17, 18 und 19 ein Sprachmodell mit OpenAI-kompatibler Schnittstelle, z. B. [Ollama](https://ollama.com)

## Einrichten

```bash
git clone https://github.com/Michdo93/openHAB-MCP-Server-Examples.git
cd openHAB-MCP-Server-Examples
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp openhab.env.example openhab.env      # Adresse und Token eintragen
source openhab.env
```

Unter Windows (PowerShell) stattdessen:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:OPENHAB_URL = "http://openhab:8080"
$env:OPENHAB_TOKEN = "oh.buch.xxxxxxxx"
```

Den Inhalt von `openhab-conf` in den Konfigurationsordner der Testinstanz kopieren (Paketinstallation: `/etc/openhab`). In den Einstellungen *In Memory* als Standard-Persistence wählen. Danach das Übungshaus mit Werten und einem künstlichen Verlauf von 28 Tagen füllen:

```bash
python werkzeuge/verlauf_erzeugen.py
```

In Memory vergisst alles bei einem Neustart von openHAB; dann das Skript erneut starten. Alle Items sind virtuell, es wird kein Gerät geschaltet.

## Inhalt

| Ordner | Kapitel | Inhalt |
|---|---|---|
| `openhab-conf` | 2 | das Übungshaus: Items mit semantischem Modell, Regel, Persistence |
| `werkzeuge` | 2 | Startwerte und Verlauf erzeugen |
| `kapitel03_rest` | 3 | REST roh, mit Client-Bibliothek, Ereignisse per SSE |
| `kapitel04_sprachmodelle` | 4 | Kontext sparen, Tool Calling von Hand |
| `kapitel05_protokoll` | 5 | MCP über stdio und HTTP mitlesen |
| `kapitel06_vergleich` | 6 | der MCP-Server, den openHAB mitbringt |
| `kapitel07_erster_server` | 7 | zwei Werkzeuge in 25 Zeilen |
| `kapitel08_werkzeuge` | 8 | dieselbe Idee, aber für Sprachmodelle gebaut |
| `kapitel09_clients` | 9 | Konfiguration für Claude Desktop, Claude Code und Codex |
| `kapitel10_tests` | 10 | Tests mit pytest und openhab-test-suite, Modelle bewerten |
| `kapitel12_sicherheit` | 12 | die Ampel und Versuche, sie zu umgehen |
| `kapitel14_einrichten` | 14 | vom Add-on bis zur Oberfläche |
| `kapitel15_regeln` | 15 | eine Regel in drei Sprachen, erst falsch, dann bewiesen |
| `kapitel16_undo` | 16 | Fehler finden, alles zurücknehmen |
| `kapitel17_chatbot` | 17 | eigener Agent und Chatbot |
| `kapitel18_sprachassistent` | 18 | Mikrofon, Whisper, Agent, Lautsprecher |
| `kapitel19_agenten` | 19 | Batterien, Vorhersage, Wächter |

Die Beispiele ab Kapitel 12 verändern die Konfiguration der Testinstanz. `python kapitel16_undo/aufraeumen.py` nimmt alles zurück.

## Lizenz

[MIT](LICENSE)
