"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class EddnJournalHeaderDTO:
    """Data transfer object for EddnJournalHeaderDTO."""

    softwareName: str
    softwareVersion: str
    uploaderID: str
    gamebuild: str | None = None
    gameversion: str | None = None
    gatewayTimestamp: str | None = None


@dataclass(frozen=True)
class EddnJournalMessageFactionsItemDTO:
    """Data transfer object for EddnJournalMessageFactionsItemDTO."""

    HappiestSystem: Any | None = None
    HomeSystem: Any | None = None
    MyReputation: Any | None = None
    SquadronFaction: Any | None = None


@dataclass(frozen=True)
class EddnJournalMessageDTO:
    """Contains all properties from the listed events in the client's journal minus Localised strings and the properties marked below as 'disallowed'"""

    StarPos: list[float]
    StarSystem: str
    SystemAddress: int
    event: Any
    timestamp: str
    ActiveFine: Any | None = None
    BoostUsed: Any | None = None
    CockpitBreach: Any | None = None
    Factions: list[EddnJournalMessageFactionsItemDTO] | None = None
    FuelLevel: Any | None = None
    FuelUsed: Any | None = None
    IsNewEntry: Any | None = None
    JumpDist: Any | None = None
    Latitude: Any | None = None
    Longitude: Any | None = None
    NewTraitsDiscovered: Any | None = None
    Traits: Any | None = None
    VoucherAmount: Any | None = None
    Wanted: Any | None = None
    horizons: bool | None = None
    odyssey: bool | None = None


@dataclass(frozen=True)
class EddnJournalDTO:
    """Data transfer object for EddnJournalDTO."""

    schemaRef: str
    header: EddnJournalHeaderDTO
    message: EddnJournalMessageDTO


__all__ = (
    "EddnJournalHeaderDTO",
    "EddnJournalMessageFactionsItemDTO",
    "EddnJournalMessageDTO",
    "EddnJournalDTO",
)
