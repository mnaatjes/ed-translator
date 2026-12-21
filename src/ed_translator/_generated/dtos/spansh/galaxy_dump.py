"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemEconomiesDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemEconomiesDTO."""

    Agriculture: float | None = None
    Colony: float | None = None
    High_Tech: float | None = None
    Industrial: float | None = None
    Military: float | None = None
    Refinery: float | None = None
    Terraforming: float | None = None
    Tourism: float | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketCommoditiesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketCommoditiesItemDTO."""

    buyPrice: int
    category: str
    commodityId: int
    demand: int
    name: str
    sellPrice: int
    supply: int
    symbol: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketDTO."""

    commodities: list[SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketCommoditiesItemDTO]
    prohibitedCommodities: list[str]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemLandingpadsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemLandingpadsDTO."""

    large: int
    medium: int
    small: int


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingModulesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingModulesItemDTO."""

    category: str
    class_: int
    moduleId: int
    name: str
    rating: str
    symbol: str
    ship: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingDTO."""

    modules: list[SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingModulesItemDTO]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardShipsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardShipsItemDTO."""

    name: str
    shipId: int
    symbol: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardDTO."""

    ships: list[SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardShipsItemDTO]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemStationsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemStationsItemDTO."""

    controllingFaction: str
    controllingFactionState: Any
    economies: SpanshSpansh_galaxy_dumpBodiesItemStationsItemEconomiesDTO
    government: str
    id: int
    market: SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketDTO
    name: str
    primaryEconomy: str
    updateTime: str
    allegiance: str | None = None
    distanceToArrival: float | None = None
    landingPads: SpanshSpansh_galaxy_dumpBodiesItemStationsItemLandingpadsDTO | None = None
    latitude: float | None = None
    longitude: float | None = None
    outfitting: SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingDTO | None = None
    realName: str | None = None
    services: list[str] | None = None
    shipyard: SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardDTO | None = None
    type: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemTimestampsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemTimestampsDTO."""

    distanceToArrival: str | None = None
    meanAnomaly: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemAtmospherecompositionDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemAtmospherecompositionDTO."""

    Carbon_dioxide: float | None = None
    Helium: float | None = None
    Hydrogen: float | None = None
    Iron: float | None = None
    Nitrogen: float | None = None
    Oxygen: float | None = None
    Silicates: float | None = None
    Sulphur_dioxide: float | None = None
    Water: float | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemBeltsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemBeltsItemDTO."""

    innerRadius: float
    mass: float
    name: str
    outerRadius: float
    type: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemMaterialsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemMaterialsDTO."""

    Iron: float
    Nickel: float
    Antimony: float | None = None
    Arsenic: float | None = None
    Cadmium: float | None = None
    Carbon: float | None = None
    Chromium: float | None = None
    Germanium: float | None = None
    Manganese: float | None = None
    Mercury: float | None = None
    Molybdenum: float | None = None
    Niobium: float | None = None
    Phosphorus: float | None = None
    Polonium: float | None = None
    Ruthenium: float | None = None
    Selenium: float | None = None
    Sulphur: float | None = None
    Technetium: float | None = None
    Tellurium: float | None = None
    Tin: float | None = None
    Tungsten: float | None = None
    Vanadium: float | None = None
    Yttrium: float | None = None
    Zinc: float | None = None
    Zirconium: float | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemParentsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemParentsItemDTO."""

    Null: int | None = None
    Planet: int | None = None
    Star: int | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsSignalsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsSignalsDTO."""

    Benitoite: int | None = None
    Monazite: int | None = None
    Painite: int | None = None
    Rhodplumsite: int | None = None
    Serendibite: int | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsDTO."""

    signals: SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsSignalsDTO
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemRingsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemRingsItemDTO."""

    innerRadius: float
    mass: float
    name: str
    outerRadius: float
    type: str
    id64: int | None = None
    signals: SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsDTO | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemSignalsSignalsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemSignalsSignalsDTO."""

    PlanetaryMiningLocation_Name: int | None = None
    SAA_SignalType_Biological: int | None = None
    SAA_SignalType_Geological: int | None = None
    SAA_SignalType_Human: int | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemSignalsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemSignalsDTO."""

    signals: SpanshSpansh_galaxy_dumpBodiesItemSignalsSignalsDTO
    updateTime: str
    genuses: list[str] | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemSolidcompositionDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemSolidcompositionDTO."""

    Ice: float
    Metal: float
    Rock: float


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpBodiesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpBodiesItemDTO."""

    bodyId: int
    id64: int
    name: str
    stations: list[SpanshSpansh_galaxy_dumpBodiesItemStationsItemDTO]
    timestamps: SpanshSpansh_galaxy_dumpBodiesItemTimestampsDTO
    type: str
    updateTime: str
    absoluteMagnitude: float | None = None
    age: int | None = None
    argOfPeriapsis: float | None = None
    ascendingNode: float | None = None
    atmosphereComposition: SpanshSpansh_galaxy_dumpBodiesItemAtmospherecompositionDTO | None = None
    atmosphereType: Any | None = None
    axialTilt: float | None = None
    belts: list[SpanshSpansh_galaxy_dumpBodiesItemBeltsItemDTO] | None = None
    distanceToArrival: float | None = None
    earthMasses: float | None = None
    gravity: float | None = None
    isLandable: bool | None = None
    luminosity: str | None = None
    mainStar: bool | None = None
    materials: SpanshSpansh_galaxy_dumpBodiesItemMaterialsDTO | None = None
    meanAnomaly: float | None = None
    orbitalEccentricity: float | None = None
    orbitalInclination: float | None = None
    orbitalPeriod: float | None = None
    parents: list[SpanshSpansh_galaxy_dumpBodiesItemParentsItemDTO] | None = None
    radius: float | None = None
    reserveLevel: str | None = None
    rings: list[SpanshSpansh_galaxy_dumpBodiesItemRingsItemDTO] | None = None
    rotationalPeriod: float | None = None
    rotationalPeriodTidallyLocked: bool | None = None
    semiMajorAxis: float | None = None
    signals: SpanshSpansh_galaxy_dumpBodiesItemSignalsDTO | None = None
    solarMasses: float | None = None
    solarRadius: float | None = None
    solidComposition: SpanshSpansh_galaxy_dumpBodiesItemSolidcompositionDTO | None = None
    spectralClass: str | None = None
    subType: str | None = None
    surfacePressure: float | None = None
    surfaceTemperature: float | None = None
    terraformingState: str | None = None
    volcanismType: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpCoordsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpCoordsDTO."""

    x: float
    y: float
    z: float


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemLandingpadsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemLandingpadsDTO."""

    large: int
    medium: int
    small: int


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemEconomiesDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemEconomiesDTO."""

    Agriculture: float | None = None
    Colony: float | None = None
    Extraction: float | None = None
    High_Tech: float | None = None
    Industrial: float | None = None
    Military: float | None = None
    Private_Enterprise: float | None = None
    Refinery: float | None = None
    Terraforming: float | None = None
    Tourism: float | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemMarketCommoditiesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemMarketCommoditiesItemDTO."""

    buyPrice: int
    category: str
    commodityId: int
    demand: int
    name: str
    sellPrice: int
    supply: int
    symbol: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemMarketDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemMarketDTO."""

    commodities: list[SpanshSpansh_galaxy_dumpStationsItemMarketCommoditiesItemDTO]
    prohibitedCommodities: list[str]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemOutfittingModulesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemOutfittingModulesItemDTO."""

    category: str
    class_: int
    moduleId: int
    name: str
    rating: str
    symbol: str
    ship: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemOutfittingDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemOutfittingDTO."""

    modules: list[SpanshSpansh_galaxy_dumpStationsItemOutfittingModulesItemDTO]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemShipyardShipsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemShipyardShipsItemDTO."""

    name: str
    shipId: int
    symbol: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemShipyardDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemShipyardDTO."""

    ships: list[SpanshSpansh_galaxy_dumpStationsItemShipyardShipsItemDTO]
    updateTime: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpStationsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpStationsItemDTO."""

    distanceToArrival: float
    government: str
    id: int
    landingPads: SpanshSpansh_galaxy_dumpStationsItemLandingpadsDTO
    name: str
    primaryEconomy: str
    services: list[str]
    type: str
    updateTime: str
    allegiance: str | None = None
    carrierDockingAccess: str | None = None
    carrierName: str | None = None
    controllingFaction: str | None = None
    controllingFactionState: Any | None = None
    economies: SpanshSpansh_galaxy_dumpStationsItemEconomiesDTO | None = None
    market: SpanshSpansh_galaxy_dumpStationsItemMarketDTO | None = None
    outfitting: SpanshSpansh_galaxy_dumpStationsItemOutfittingDTO | None = None
    realName: str | None = None
    shipyard: SpanshSpansh_galaxy_dumpStationsItemShipyardDTO | None = None
    state: str | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpControllingfactionPendingstatesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpControllingfactionPendingstatesItemDTO."""

    state: str
    trend: float


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpControllingfactionDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpControllingfactionDTO."""

    allegiance: str
    government: str
    name: str
    pendingStates: list[SpanshSpansh_galaxy_dumpControllingfactionPendingstatesItemDTO]


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpFactionsItemActivestatesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpFactionsItemActivestatesItemDTO."""

    state: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpFactionsItemPendingstatesItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpFactionsItemPendingstatesItemDTO."""

    state: str
    trend: float


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpFactionsItemDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpFactionsItemDTO."""

    allegiance: str
    government: str
    influence: float
    name: str
    state: str
    activeStates: list[SpanshSpansh_galaxy_dumpFactionsItemActivestatesItemDTO] | None = None
    pendingStates: list[SpanshSpansh_galaxy_dumpFactionsItemPendingstatesItemDTO] | None = None


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpTimestampsDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpTimestampsDTO."""

    factions: str


@dataclass(frozen=True)
class SpanshSpansh_galaxy_dumpDTO:
    """Data transfer object for SpanshSpansh_galaxy_dumpDTO."""

    bodies: list[SpanshSpansh_galaxy_dumpBodiesItemDTO]
    coords: SpanshSpansh_galaxy_dumpCoordsDTO
    date: str
    id64: int
    name: str
    stations: list[SpanshSpansh_galaxy_dumpStationsItemDTO]
    allegiance: Any | None = None
    bodyCount: int | None = None
    controllingFaction: SpanshSpansh_galaxy_dumpControllingfactionDTO | None = None
    factions: list[SpanshSpansh_galaxy_dumpFactionsItemDTO] | None = None
    government: str | None = None
    population: int | None = None
    primaryEconomy: str | None = None
    secondaryEconomy: str | None = None
    security: str | None = None
    timestamps: SpanshSpansh_galaxy_dumpTimestampsDTO | None = None


__all__ = (
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemEconomiesDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketCommoditiesItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemMarketDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemLandingpadsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingModulesItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemOutfittingDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardShipsItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemShipyardDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemStationsItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemTimestampsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemAtmospherecompositionDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemBeltsItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemMaterialsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemParentsItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsSignalsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemRingsItemSignalsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemRingsItemDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemSignalsSignalsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemSignalsDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemSolidcompositionDTO",
    "SpanshSpansh_galaxy_dumpBodiesItemDTO",
    "SpanshSpansh_galaxy_dumpCoordsDTO",
    "SpanshSpansh_galaxy_dumpStationsItemLandingpadsDTO",
    "SpanshSpansh_galaxy_dumpStationsItemEconomiesDTO",
    "SpanshSpansh_galaxy_dumpStationsItemMarketCommoditiesItemDTO",
    "SpanshSpansh_galaxy_dumpStationsItemMarketDTO",
    "SpanshSpansh_galaxy_dumpStationsItemOutfittingModulesItemDTO",
    "SpanshSpansh_galaxy_dumpStationsItemOutfittingDTO",
    "SpanshSpansh_galaxy_dumpStationsItemShipyardShipsItemDTO",
    "SpanshSpansh_galaxy_dumpStationsItemShipyardDTO",
    "SpanshSpansh_galaxy_dumpStationsItemDTO",
    "SpanshSpansh_galaxy_dumpControllingfactionPendingstatesItemDTO",
    "SpanshSpansh_galaxy_dumpControllingfactionDTO",
    "SpanshSpansh_galaxy_dumpFactionsItemActivestatesItemDTO",
    "SpanshSpansh_galaxy_dumpFactionsItemPendingstatesItemDTO",
    "SpanshSpansh_galaxy_dumpFactionsItemDTO",
    "SpanshSpansh_galaxy_dumpTimestampsDTO",
    "SpanshSpansh_galaxy_dumpDTO",
)
