from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from . import WeatherStation


class ExternalIdType(Base):
    __tablename__ = "external_id_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    description: Mapped[str] = mapped_column(String)

    external_ids: Mapped[list[ExternalId]] = relationship(
        "ExternalId", back_populates="source_type"
    )


class ExternalId(Base):
    __tablename__ = "external_ids"

    __table_args__ = (
        UniqueConstraint("source_type_id", "code", name="uq_external_ids_source_type_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    station_id: Mapped[int] = mapped_column(ForeignKey("weather_stations.id"))
    source_type_id: Mapped[int] = mapped_column(
        ForeignKey("external_id_types.id")
    )
    code: Mapped[str] = mapped_column(String)

    station: Mapped[WeatherStation] = relationship(
        "WeatherStation", back_populates="external_ids"
    )
    source_type: Mapped[ExternalIdType] = relationship(
        "ExternalIdType", back_populates="external_ids"
    )
