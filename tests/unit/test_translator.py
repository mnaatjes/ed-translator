"""Unit and golden-fixture tests for EdTranslator facade and domain mappers."""

from __future__ import annotations

import pytest

from ed_translator import EdTranslator, TranslationError, create_translator


def test_create_translator_and_supported_targets() -> None:
    translator = create_translator()
    assert isinstance(translator, EdTranslator)
    targets = translator.supported_targets()
    assert ("eddn", "journal") in targets
    assert ("inara", "inapi_v1") in targets
    assert ("spansh", "galaxy_dump") in targets


def test_eddn_journal_round_trip_and_disallowed_stripping() -> None:
    translator = create_translator()
    outbound = translator.to_vendor(
        {
            "event": "FSDJump",
            "timestamp": "2026-12-21T18:00:00+00:00",
            "StarSystem": "Sol",
            "StarPos": [0, 0, 0],
            "StarSystem_Localised": "Sol",
        },
        "eddn",
        "journal",
    )
    assert outbound["timestamp"] == "2026-12-21T18:00:00Z"
    assert outbound["StarPos"] == [0.0, 0.0, 0.0]
    assert "StarSystem_Localised" not in outbound

    inbound = translator.from_vendor({"message": outbound}, "eddn", "journal")
    assert inbound["event"] == "FSDJump"
    assert inbound["StarSystem"] == "Sol"


def test_inara_inapi_v1_round_trip() -> None:
    translator = create_translator()
    out = translator.to_vendor(
        {
            "eventName": "setCommanderRank",
            "eventTimestamp": "2026-12-21T18:00:00Z",
            "eventData": {"rankName": "combat", "rankValue": 5},
        },
        "inara",
        "inapi_v1",
    )
    assert out["eventName"] == "setCommanderRank"
    assert out["eventData"]["rankValue"] == 5

    back = translator.from_vendor(out, "inara", "inapi_v1")
    assert back["eventTimestamp"] == "2026-12-21T18:00:00Z"


def test_spansh_galaxy_dump_normalization() -> None:
    translator = create_translator()
    record = {
        "name": "Sol",
        "coords": {"x": 0, "y": 0, "z": 0},
        "bodies": [
            {"name": "Sol", "type": "STAR", "subType": "G"},
            {"name": "Earth", "type": "PLANET"},
        ],
    }
    norm = translator.from_vendor(record, "spansh", "galaxy_dump")
    assert norm["coords"] == [0.0, 0.0, 0.0]
    assert norm["bodies"][0]["type"] == "Star"
    assert norm["bodies"][0]["starClass"] == "G"
    assert norm["bodies"][1]["type"] == "Planet"

    out = translator.to_vendor({"name": "Sol", "coords": [1, 2, 3]}, "spansh", "galaxy_dump")
    assert out["coords"] == {"x": 1.0, "y": 2.0, "z": 3.0}


def test_translation_errors_fail_loudly() -> None:
    translator = create_translator()
    with pytest.raises(TranslationError, match="Unsupported translation target"):
        translator.to_vendor({}, "unknown", "endpoint")

    with pytest.raises(TranslationError, match="Missing required field 'StarSystem'"):
        translator.to_vendor(
            {"event": "FSDJump", "timestamp": "2026-12-21T18:00:00Z"},
            "eddn",
            "journal",
        )
