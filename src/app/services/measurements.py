from datetime import datetime
from math import isfinite

from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload

from app.models import Measurement, MeasurementParameter


class MeasurementCRUD:
    def __init__(self):
        pass

    def validate(self, measured_at: datetime, value: float):
        if measured_at.tzinfo is None or measured_at.utcoffset() is None:
            raise ValueError("Необходимо указать часовой пояс")

        if not isfinite(value):
            raise ValueError("Некорректное значение измерения")

    def apply_filters(self,
                      stmt,
                      station_id: int | None,
                      parameter_id: int | None,
                      measured_from: datetime | None,
                      measured_to: datetime | None,
                      min_value: float | None,
                      max_value: float | None):
        if station_id is not None:
            stmt = stmt.where(
                Measurement.station_id == station_id
            )

        if parameter_id is not None:
            stmt = stmt.where(
                Measurement.parameter_id == parameter_id
            )

        if measured_from is not None:
            stmt = stmt.where(
                Measurement.measured_at >= measured_from
            )

        if measured_to is not None:
            stmt = stmt.where(
                Measurement.measured_at <= measured_to
            )

        if min_value is not None:
            stmt = stmt.where(
                Measurement.value >= min_value
            )

        if max_value is not None:
            stmt = stmt.where(
                Measurement.value <= max_value
            )

        return stmt

    def get_data(self,
                 sess: Session,
                 station_id: int | None = None,
                 parameter_id: int | None = None,
                 measured_from: datetime | None = None,
                 measured_to: datetime | None = None,
                 min_value: float | None = None,
                 max_value: float | None = None,
                 sort_by: str = "id",
                 descending: bool = False,
                 limit: int = 50,
                 offset: int = 0):
        stmt = select(Measurement).options(
            joinedload(Measurement.station),
            joinedload(Measurement.parameter).joinedload(MeasurementParameter.unit),
        )

        stmt = self.apply_filters(
            stmt,
            station_id,
            parameter_id,
            measured_from,
            measured_to,
            min_value,
            max_value,
        )

        column = Measurement.__table__.columns[sort_by]

        if descending:
            stmt = stmt.order_by(column.desc())
        else:
            stmt = stmt.order_by(column.asc())

        if sort_by != "id":
            stmt = stmt.order_by(Measurement.id)

        stmt = stmt.limit(limit).offset(offset)

        return sess.scalars(stmt).all()

    def get_count(self,
                  sess: Session,
                  station_id: int | None = None,
                  parameter_id: int | None = None,
                  measured_from: datetime | None = None,
                  measured_to: datetime | None = None,
                  min_value: float | None = None,
                  max_value: float | None = None):
        stmt = select(func.count()).select_from(Measurement)

        stmt = self.apply_filters(
            stmt,
            station_id,
            parameter_id,
            measured_from,
            measured_to,
            min_value,
            max_value,
        )

        return sess.scalar(stmt)

    def get_by_id(self, sess: Session, measurement_id: int):
        stmt = (
            select(Measurement)
            .options(
                joinedload(Measurement.station),
                joinedload(Measurement.parameter).joinedload(MeasurementParameter.unit),
            )
            .where(Measurement.id == measurement_id)
        )

        return sess.scalar(stmt)

    def create(self,
               sess: Session,
               station_id: int,
               parameter_id: int,
               measured_at: datetime,
               value: float):
        self.validate(measured_at, value)

        measurement = Measurement(
            station_id=station_id,
            parameter_id=parameter_id,
            measured_at=measured_at,
            value=value,
        )

        sess.add(measurement)
        sess.flush()

        return measurement

    def update(self,
               sess: Session,
               measurement: Measurement,
               station_id: int,
               parameter_id: int,
               measured_at: datetime,
               value: float):
        self.validate(measured_at, value)

        measurement.station_id = station_id
        measurement.parameter_id = parameter_id
        measurement.measured_at = measured_at
        measurement.value = value

        sess.flush()

    def delete(self, sess: Session, measurement: Measurement):
        sess.delete(measurement)
        sess.flush()
