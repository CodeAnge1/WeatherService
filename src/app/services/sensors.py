from datetime import date

from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload

from app.models import Sensor


class SensorCRUD:
    def __init__(self):
        pass

    def validate(self,
                 number: str,
                 installed_at: date,
                 removed_at: date | None,
                 status: str):
        if not number.strip():
            raise ValueError("Номер датчика не может быть пустым")

        if not status.strip():
            raise ValueError("Статус датчика не может быть пустым")

        if removed_at is not None and removed_at < installed_at:
            raise ValueError("Дата снятия не может быть раньше даты установки")

    def apply_filters(self,
                      stmt,
                      number: str | None,
                      station_id: int | None,
                      sensor_type_id: int | None,
                      status: str | None,
                      installed_from: date | None,
                      installed_to: date | None,
                      removed_from: date | None,
                      removed_to: date | None,
                      is_installed: bool | None):
        if number:
            stmt = stmt.where(
                Sensor.number.ilike(f"%{number}%")
            )

        if station_id is not None:
            stmt = stmt.where(
                Sensor.station_id == station_id
            )

        if sensor_type_id is not None:
            stmt = stmt.where(
                Sensor.sensor_type_id == sensor_type_id
            )

        if status:
            stmt = stmt.where(
                Sensor.status == status
            )

        if installed_from is not None:
            stmt = stmt.where(
                Sensor.installed_at >= installed_from
            )

        if installed_to is not None:
            stmt = stmt.where(
                Sensor.installed_at <= installed_to
            )

        if removed_from is not None:
            stmt = stmt.where(
                Sensor.removed_at >= removed_from
            )

        if removed_to is not None:
            stmt = stmt.where(
                Sensor.removed_at <= removed_to
            )

        if is_installed is not None:
            if is_installed:
                stmt = stmt.where(
                    Sensor.removed_at.is_(None)
                )
            else:
                stmt = stmt.where(
                    Sensor.removed_at.is_not(None)
                )

        return stmt

    def get_data(self,
                 sess: Session,
                 number: str | None = None,
                 station_id: int | None = None,
                 sensor_type_id: int | None = None,
                 status: str | None = None,
                 installed_from: date | None = None,
                 installed_to: date | None = None,
                 removed_from: date | None = None,
                 removed_to: date | None = None,
                 is_installed: bool | None = None,
                 sort_by: str = "id",
                 descending: bool = False,
                 limit: int = 50,
                 offset: int = 0):
        stmt = select(Sensor).options(
            joinedload(Sensor.station),
            joinedload(Sensor.sensor_type),
        )
        stmt = self.apply_filters(
            stmt,
            number,
            station_id,
            sensor_type_id,
            status,
            installed_from,
            installed_to,
            removed_from,
            removed_to,
            is_installed,
        )

        column = Sensor.__table__.columns[sort_by]

        if descending:
            stmt = stmt.order_by(column.desc())
        else:
            stmt = stmt.order_by(column.asc())

        if sort_by != "id":
            stmt = stmt.order_by(Sensor.id)

        stmt = stmt.limit(limit).offset(offset)
        return sess.scalars(stmt).all()

    def get_count(self,
                  sess: Session,
                  number: str | None = None,
                  station_id: int | None = None,
                  sensor_type_id: int | None = None,
                  status: str | None = None,
                  installed_from: date | None = None,
                  installed_to: date | None = None,
                  removed_from: date | None = None,
                  removed_to: date | None = None,
                  is_installed: bool | None = None):
        stmt = select(func.count()).select_from(Sensor)
        stmt = self.apply_filters(
            stmt,
            number,
            station_id,
            sensor_type_id,
            status,
            installed_from,
            installed_to,
            removed_from,
            removed_to,
            is_installed,
        )
        return sess.scalar(stmt)

    def get_by_id(self, sess: Session, sensor_id: int):
        stmt = (
            select(Sensor)
            .options(
                joinedload(Sensor.station),
                joinedload(Sensor.sensor_type),
            )
            .where(Sensor.id == sensor_id)
        )
        return sess.scalar(stmt)

    def create(self,
               sess: Session,
               station_id: int,
               sensor_type_id: int,
               number: str,
               installed_at: date,
               removed_at: date | None,
               status: str):
        self.validate(number, installed_at, removed_at, status)

        sensor = Sensor(
            station_id=station_id,
            sensor_type_id=sensor_type_id,
            number=number.strip(),
            installed_at=installed_at,
            removed_at=removed_at,
            status=status.strip(),
        )
        sess.add(sensor)
        sess.flush()
        return sensor

    def update(self,
               sess: Session,
               sensor: Sensor,
               station_id: int,
               sensor_type_id: int,
               number: str,
               installed_at: date,
               removed_at: date | None,
               status: str):
        self.validate(number, installed_at, removed_at, status)
        sensor.station_id = station_id
        sensor.sensor_type_id = sensor_type_id
        sensor.number = number.strip()
        sensor.installed_at = installed_at
        sensor.removed_at = removed_at
        sensor.status = status.strip()
        sess.flush()

    def delete(self, sess: Session, sensor: Sensor):
        sess.delete(sensor)
        sess.flush()
