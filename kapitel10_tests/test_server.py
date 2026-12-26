"""Tests für den Server aus Kapitel 8: der Server im selben Prozess, dahinter ein echtes openHAB."""

import os
import sys
from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError
from openhab import Items, OpenHABClient
from openhab_test_suite import ItemTester

sys.path.insert(0, str(Path(__file__).parents[1] / "kapitel08_werkzeuge"))
from server import mcp  # noqa: E402

LICHT = "Kueche_Lampe_Licht"
openhab = OpenHABClient(os.environ["OPENHAB_URL"], token=os.environ["OPENHAB_TOKEN"])


@pytest.fixture(autouse=True)
def licht_wie_vorher():
    """Jeder Test hinterlässt das Haus so, wie er es vorgefunden hat."""
    items = Items(openhab)
    vorher = items.getItemState(LICHT)
    yield
    items.sendCommand(LICHT, vorher)


async def aufrufen(werkzeug, **argumente):
    async with Client(mcp) as client:
        return (await client.call_tool(werkzeug, argumente)).content[0].text


async def test_schalten_kommt_in_openhab_an():
    await aufrufen("schalte", item=LICHT, befehl="35")
    assert ItemTester(openhab).checkItemHasState(LICHT, "35")  # unabhängig nachgemessen


@pytest.mark.parametrize(
    "item,befehl,hinweis",
    [
        (LICHT, "heller", "Invalid command"),
        ("Kuechenlicht", "ON", "not found"),
        ("Flur_Haustuer_Kontakt", "OPEN", "Sensor"),
    ],
)
async def test_fehler_sind_fehler(item, befehl, hinweis):
    with pytest.raises(ToolError, match=hinweis):
        await aufrufen("schalte", item=item, befehl=befehl)


async def test_suche_bleibt_kurz():
    text = await aufrufen("suche_items", text="temperatur", hoechstens=2)
    assert len(text.splitlines()) == 3 and "weitere" in text


async def test_jedes_werkzeug_ist_beschrieben():
    async with Client(mcp) as client:
        for werkzeug in await client.list_tools():
            assert werkzeug.description
            for name, schema in werkzeug.input_schema["properties"].items():
                assert "description" in schema or "default" in schema, (
                    f"{werkzeug.name}.{name}"
                )
