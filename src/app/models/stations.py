from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer, String, Text, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import Region, Sensor, Measurement, ExternalId


class StationStatus(Base):
    __tablename__ = "station_statuses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)

    stations: Mapped[list[WeatherStation]] = relationship(
        "WeatherStation", back_populates="status"
    )


class WeatherStation(Base):
    __tablename__ = "weather_stations"

    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="longitude"),
    )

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
    info: Mapped[StationInfo | None] = relationship(
        "StationInfo", back_populates="station", cascade="all, delete-orphan"
    )


class StationInfo(Base):
    __tablename__ = "station_info"

    station_id: Mapped[int] = mapped_column(
        ForeignKey("weather_stations.id", ondelete="CASCADE"), 
        primary_key=True
    )

    address: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    station: Mapped[WeatherStation] = relationship(
        "WeatherStation", back_populates="info"
    )
