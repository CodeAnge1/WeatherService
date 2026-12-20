from datetime import date

from faker import Faker
from sqlalchemy.orm import Session

from app.models import Sensor, SensorType, WeatherStation

SENSOR_TYPES = [
    "Термометр",
    "Гигрометр",
    "Барометр",
    "Анемометр",
    "Осадкомер",
]


def generate_sensor_types(session: Session) -> list[SensorType]:
    sensor_types = []
    for name in SENSOR_TYPES:
        sensor_type = SensorType(name=name)
        session.add(sensor_type)
        sensor_types.append(sensor_type)
    return sensor_types


def generate_sensors(session: Session, stations: dict[str, WeatherStation], sensor_types: list[SensorType], fake: Faker) -> None:
    for station in stations.values():
        for sensor_type in sensor_types:
            sensor = Sensor(
                station=station,
                sensor_type=sensor_type,
                number=fake.unique.numerify(text="SN-##########"),
                installed_at=fake.date_between(
                    start_date=date(2015, 1, 1),
                    end_date=date(2025, 12, 31),
                ),
                removed_at=None,
                status="Работает",
            )
            session.add(sensor)
