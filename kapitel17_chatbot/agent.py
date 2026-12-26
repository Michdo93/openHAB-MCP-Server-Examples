"""Ein kleiner Agent: verbindet ein Sprachmodell mit beliebigen MCP-Servern.

Das Modell läuft hinter einer OpenAI-kompatiblen Schnittstelle, z. B. Ollama:
    LLM_URL=http://localhost:11434/v1  LLM_MODEL=qwen3:8b
"""

import json
import os

import httpx
from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult

ANWEISUNG = (
    "Du hilfst in einem Smart Home. Antworte kurz, auf Deutsch und ohne Fachbegriffe. "
    "Nutze die Werkzeuge, statt zu raten. Sage nur, was die Werkzeuge bestätigt haben."
)


async def im_terminal_fragen(nachricht, antworttyp, parameter, kontext):
    """Wird aufgerufen, wenn der Server die Zustimmung eines Menschen verlangt."""
    ja = input(f"\n  RÜCKFRAGE  {nachricht}\n  [j/N] ").strip().lower() == "j"
    return ElicitResult(
        action="accept" if ja else "decline", content={"allow": True} if ja else None
    )


class Agent:
    def __init__(self, server, rueckfrage=im_terminal_fragen, schritte=10):
        self.mcp = Client(server, elicitation_handler=rueckfrage)
        self.llm = httpx.AsyncClient(
            base_url=os.environ.get("LLM_URL", "http://localhost:11434/v1"),
            headers={
                "Authorization": "Bearer " + os.environ.get("LLM_API_KEY", "ollama")
            },
            timeout=300,
        )
        self.modell = os.environ.get("LLM_MODEL", "qwen3:8b")
        self.schritte = schritte
        self.verlauf = [{"role": "system", "content": ANWEISUNG}]

    async def __aenter__(self):
        await self.mcp.__aenter__()
        self.werkzeuge = [
            {
                "type": "function",
                "function": {
                    "name": w.name,
                    "description": w.description,
                    "parameters": w.input_schema,
                },
            }
            for w in await self.mcp.list_tools()
        ]
        return self

    async def __aexit__(self, *fehler):
        await self.llm.aclose()
        await self.mcp.__aexit__(*fehler)

    async def _denken(self):
        daten = {
            "model": self.modell,
            "messages": self.verlauf,
            "tools": self.werkzeuge,
        }
        antwort = await self.llm.post("chat/completions", json=daten)
        antwort.raise_for_status()
        return antwort.json()["choices"][0]["message"]

    async def _handeln(self, aufruf):
        name = aufruf["function"]["name"]
        try:
            argumente = json.loads(aufruf["function"]["arguments"] or "{}")
        except ValueError:
            return "Fehler: Die Argumente sind kein gültiges JSON."
        ergebnis = await self.mcp.call_tool(name, argumente, raise_on_error=False)
        text = "\n".join(teil.text for teil in ergebnis.content if teil.type == "text")
        print(f"  · {name} {argumente}" + (" → Fehler" if ergebnis.is_error else ""))
        return ("Fehler: " if ergebnis.is_error else "") + text

    async def fragen(self, text):
        """Eine Runde: denken, handeln, denken ... bis das Modell antwortet statt aufzurufen."""
        self.verlauf.append({"role": "user", "content": text})
        for _ in range(self.schritte):
            nachricht = await self._denken()
            self.verlauf.append(nachricht)
            aufrufe = nachricht.get("tool_calls") or []
            if not aufrufe:
                return nachricht["content"]
            for aufruf in aufrufe:
                self.verlauf.append(
                    {
                        "role": "tool",
                        "tool_call_id": aufruf["id"],
                        "content": await self._handeln(aufruf),
                    }
                )
        return "Ich komme hier nicht weiter. Bitte stellen Sie die Frage anders."
