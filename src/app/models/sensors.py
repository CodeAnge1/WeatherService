from __future__ import annotations
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import WeatherStation


class SensorType(Base):
    __tablename__ = "sensor_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)

    sensors: Mapped[list[Sensor]] = relationship(
        "Sensor", back_populates="sensor_type"
    )


class Sensor(Base):
    __tablename__ = "sensors"

    __table_args__ = (
        CheckConstraint("removed_at IS NULL OR removed_at >= installed_at", name="removed_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    station_id: Mapped[int] = mapped_column(ForeignKey("weather_stations.id"))
    sensor_type_id: Mapped[int] = mapped_column(ForeignKey("sensor_types.id"))
    number: Mapped[str] = mapped_column(String)
    installed_at: Mapped[date] = mapped_column(Date)
    removed_at: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String)

    station: Mapped[WeatherStation] = relationship(
        "WeatherStation", back_populates="sensors"
    )
    sensor_type: Mapped[SensorType] = relationship(
        "SensorType", back_populates="sensors"
    )
