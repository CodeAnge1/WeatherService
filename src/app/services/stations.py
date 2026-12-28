from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload

from app.models import WeatherStation, Region


class WeatherStationCRUD:
    def __init__(self):
        pass

    def validate(self, name: str, latitude: float, longitude: float):
        if not name.strip():
            raise ValueError("Название станции не может быть пустым")
        if not -90 <= latitude <= 90:
            raise ValueError("Широта должна быть от -90 до 90")
        if not -180 <= longitude <= 180:
            raise ValueError("Долгота должна быть от -180 до 180")

    def apply_filters(self, 
                      stmt, 
                      name: str | None, 
                      country_id: int | None, 
                      region_id: int | None, 
                      status_id: int | None):
        if name:
            stmt = stmt.where(
                WeatherStation.name.ilike(f"%{name}%")
            )

        if country_id is not None:
            stmt = stmt.where(
                WeatherStation.region.has(
                    Region.country_id == country_id
                )
            )

        if region_id is not None:
            stmt = stmt.where(
                WeatherStation.region_id == region_id
            )

        if status_id is not None:
            stmt = stmt.where(
                WeatherStation.status_id == status_id
            )
        return stmt

    def get_data(self, 
                 sess: Session, 
                 name: str | None = None, 
                 country_id: int | None = None, 
                 region_id: int | None = None, 
                 status_id: int | None = None, 
                 sort_by: str = "id", 
                 descending: bool = False, 
                 limit: int = 50, 
                 offset: int = 0):
        stmt = select(WeatherStation).options(
            joinedload(WeatherStation.region).joinedload(Region.country),
            joinedload(WeatherStation.status),
            joinedload(WeatherStation.info),
        )

        stmt = self.apply_filters(stmt, name, country_id, region_id, status_id)

        column = WeatherStation.__table__.columns[sort_by]

        if descending:
            stmt = stmt.order_by(column.desc())
        else:
            stmt = stmt.order_by(column.asc())

        if sort_by != "id":
            stmt = stmt.order_by(WeatherStation.id)

        stmt = stmt.limit(limit).offset(offset)

        return sess.scalars(stmt).all()

    def get_count(self, 
                  sess: Session, 
                  name: str | None = None, 
                  country_id: int | None = None, 
                  region_id: int | None = None, 
                  status_id: int | None = None):
        stmt = select(func.count()).select_from(WeatherStation)
        stmt = self.apply_filters(
            stmt,
            name,
            country_id,
            region_id,
            status_id,
        )
        return sess.scalar(stmt)

    def get_by_id(self, sess: Session, station_id: int):
        stmt = (
            select(WeatherStation)
            .options(
                joinedload(WeatherStation.region).joinedload(Region.country),
                joinedload(WeatherStation.status),
                joinedload(WeatherStation.info),
            )
            .where(WeatherStation.id == station_id)
        )
        return sess.scalar(stmt)

    def create(self, sess: Session, name: str, region_id: int, latitude: float, longitude: float, altitude: float, status_id: int):
        self.validate(name, latitude, longitude)
        station = WeatherStation(
            name=name.strip(),
            region_id=region_id,
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            status_id=status_id,
        )
        sess.add(station)
        sess.flush()
        return station

    def update(self, sess: Session, station: WeatherStation, name: str, region_id: int, latitude: float, longitude: float, altitude: float, status_id: int):
        self.validate(name, latitude, longitude)
        station.name = name.strip()
        station.region_id = region_id
        station.latitude = latitude
        station.longitude = longitude
        station.altitude = altitude
        station.status_id = status_id
        sess.flush()

    def delete(self, sess: Session, station: WeatherStation):
        sess.delete(station)
        sess.flush()