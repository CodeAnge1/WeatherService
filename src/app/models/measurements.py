from __future__ import annotations
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import WeatherStation


class MeasurementUnit(Base):
    __tablename__ = "measurement_units"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    symbol: Mapped[str] = mapped_column(String)

    parameters: Mapped[list[MeasurementParameter]] = relationship(
        "MeasurementParameter", back_populates="unit"
    )


class MeasurementParameter(Base):
    __tablename__ = "measurement_parameters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    unit_id: Mapped[int] = mapped_column(ForeignKey("measurement_units.id"))

    unit: Mapped[MeasurementUnit] = relationship(
        "MeasurementUnit", back_populates="parameters"
    )
    measurements: Mapped[list[Measurement]] = relationship(
        "Measurement", back_populates="parameter"
    )


class Measurement(Base):
    __tablename__ = "measurements"

    __table_args__ = (
        UniqueConstraint("station_id", "parameter_id", "measured_at", name="uq_measurements_station_parameter_measured"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    station_id: Mapped[int] = mapped_column(ForeignKey("weather_stations.id"))
    parameter_id: Mapped[int] = mapped_column(
        ForeignKey("measurement_parameters.id")
    )
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    value: Mapped[float] = mapped_column(Float)

    station: Mapped[WeatherStation] = relationship(
        "WeatherStation", back_populates="measurements"
    )
    parameter: Mapped[MeasurementParameter] = relationship(
        "MeasurementParameter", back_populates="measurements"
    )
