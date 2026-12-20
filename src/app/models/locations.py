from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import WeatherStation


class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    international_code: Mapped[str] = mapped_column(String, unique=True)

    regions: Mapped[list[Region]] = relationship(
        "Region", back_populates="country"
    )


class Region(Base):
    __tablename__ = "regions"

    __table_args__ = (
        UniqueConstraint("country_id", "name", name="uq_regions_country_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    country_id: Mapped[int] = mapped_column(
        ForeignKey("countries.id")
    )
    name: Mapped[str] = mapped_column(String)

    country: Mapped[Country] = relationship(
        "Country", back_populates="regions"
    )
    stations: Mapped[list[WeatherStation]] = relationship(
        "WeatherStation", back_populates="region"
    )
