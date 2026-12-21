"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class InaraInara_inapi_v1EventsItemEventdataRanksDTO:
    """Data transfer object for InaraInara_inapi_v1EventsItemEventdataRanksDTO."""

    combat: int
    exploration: int
    trade: int


@dataclass(frozen=True)
class InaraInara_inapi_v1EventsItemEventdataDTO:
    """Data transfer object for InaraInara_inapi_v1EventsItemEventdataDTO."""

    ranks: InaraInara_inapi_v1EventsItemEventdataRanksDTO | None = None
    searchName: str | None = None
    userID: int | None = None
    userName: str | None = None


@dataclass(frozen=True)
class InaraInara_inapi_v1EventsItemDTO:
    """Data transfer object for InaraInara_inapi_v1EventsItemDTO."""

    eventCustomID: int | None = None
    eventData: InaraInara_inapi_v1EventsItemEventdataDTO | None = None
    eventName: str | None = None
    eventStatus: int | None = None
    eventStatusText: str | None = None
    eventTimestamp: str | None = None


@dataclass(frozen=True)
class InaraInara_inapi_v1HeaderEventdataDTO:
    """Data transfer object for InaraInara_inapi_v1HeaderEventdataDTO."""

    userID: int
    userName: str


@dataclass(frozen=True)
class InaraInara_inapi_v1HeaderDTO:
    """Data transfer object for InaraInara_inapi_v1HeaderDTO."""

    APIkey: str | None = None
    appName: str | None = None
    appVersion: str | None = None
    commanderFrontierID: str | None = None
    commanderName: str | None = None
    eventData: InaraInara_inapi_v1HeaderEventdataDTO | None = None
    eventStatus: int | None = None
    isBeingDeveloped: bool | None = None


@dataclass(frozen=True)
class InaraInara_inapi_v1DTO:
    """Data transfer object for InaraInara_inapi_v1DTO."""

    eventCustomID: int | None = None
    eventData: Any | None = None
    eventName: str | None = None
    eventStatus: int | None = None
    eventTimestamp: str | None = None
    events: list[InaraInara_inapi_v1EventsItemDTO] | None = None
    header: InaraInara_inapi_v1HeaderDTO | None = None


__all__ = (
    "InaraInara_inapi_v1EventsItemEventdataRanksDTO",
    "InaraInara_inapi_v1EventsItemEventdataDTO",
    "InaraInara_inapi_v1EventsItemDTO",
    "InaraInara_inapi_v1HeaderEventdataDTO",
    "InaraInara_inapi_v1HeaderDTO",
    "InaraInara_inapi_v1DTO",
)
