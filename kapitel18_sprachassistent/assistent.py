"""Sprachassistent: Mikrofon -> Whisper -> Agent aus Kapitel 17 -> Lautsprecher.

    python assistent.py                Enter drücken, sprechen, Antwort hören
    python assistent.py --text         tippen statt sprechen (zum Testen)
    python assistent.py --datei x.wav  eine Aufnahme auswerten

Pakete: faster-whisper sounddevice numpy; Sprachausgabe über openHAB (Voice und Audio Sink).
"""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from fastmcp.client.transports import StdioTransport
from openhab import Audio, OpenHABClient, Voice

sys.path.insert(0, str(Path(__file__).parents[1] / "kapitel17_chatbot"))
from agent import Agent  # noqa: E402

RATE = 16000


async def nein(*_):
    """Per Sprache wird nichts Gefährliches bestätigt: Jeder im Raum könnte ja sagen."""
    from fastmcp.client.elicitation import ElicitResult

    return ElicitResult(action="decline")


def aufnehmen(sekunden=5):
    import sounddevice

    print("Ich höre zu ...")
    ton = sounddevice.rec(sekunden * RATE, samplerate=RATE, channels=1, dtype="float32")
    sounddevice.wait()
    return ton[:, 0]


def ohr():
    """Lädt Whisper einmal und liefert eine Funktion Ton -> Text."""
    from faster_whisper import WhisperModel

    modell = WhisperModel(
        os.environ.get("WHISPER", "small"), device="auto", compute_type="int8"
    )

    def verstehen(ton):
        abschnitte, _ = modell.transcribe(ton, language="de", vad_filter=True)
        return " ".join(a.text.strip() for a in abschnitte)

    return verstehen


def mund():
    """Spricht über openHAB. Ohne Stimme oder Lautsprecher bleibt es beim Text."""
    client = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])
    stimme, senke = Voice(client).getDefaultVoice(), Audio(client).getDefaultSink()
    if not (
        isinstance(stimme, dict)
        and stimme.get("id")
        and isinstance(senke, dict)
        and senke.get("id")
    ):
        print("(openHAB hat keine Stimme oder keinen Lautsprecher, ich schreibe nur)")
        return lambda text: None
    return lambda text: Voice(client).sayText(text, stimme["id"], senke["id"])


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", action="store_true")
    parser.add_argument("--datei")
    wahl = parser.parse_args()
    verstehen = None if wahl.text else ohr()
    sprechen = mund()
    server = StdioTransport(
        "ohmcp",
        ["serve", "--profile", "control", "--tools", "mini"],
        env=dict(os.environ),
    )
    async with Agent(server, rueckfrage=nein) as agent:
        while True:
            if wahl.datei:
                frage = verstehen(wahl.datei)
            else:
                eingabe = await asyncio.to_thread(
                    input, "Text: " if wahl.text else "Enter: "
                )
                if wahl.text and not eingabe:
                    break
                frage = eingabe if wahl.text else verstehen(aufnehmen())
            if frage:
                print("Verstanden:", frage)
                antwort = await agent.fragen(frage)
                print("Antwort:   ", antwort)
                sprechen(antwort)
            if wahl.datei:
                break


asyncio.run(main())
