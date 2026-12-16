from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import Region, Sensor, Measurement, ExternalId


class StationStatus(Base):
    __tablename__ = "station_statuses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)

    stations: Mapped[list[WeatherStation]] = relationship(
        "WeatherStation", back_populates="status"
    )


class WeatherStation(Base):
    __tablename__ = "weather_stations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    region_id: Mapped[int] = mapped_column(ForeignKey("regions.id"))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    altitude: Mapped[float] = mapped_column(Float)
    status_id: Mapped[int] = mapped_column(ForeignKey("station_statuses.id"))

    region: Mapped[Region] = relationship(
        "Region", back_populates="stations"
    )
    status: Mapped[StationStatus] = relationship(
        "StationStatus", back_populates="stations"
    )
    sensors: Mapped[list[Sensor]] = relationship(
        "Sensor", back_populates="station"
    )
    measurements: Mapped[list[Measurement]] = relationship(
        "Measurement", back_populates="station"
    )
    external_ids: Mapped[list[ExternalId]] = relationship(
        "ExternalId", back_populates="station"
    )
