import json
from getpass import getpass

import pyarrow.parquet as pq
from faker import Faker
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import Session

from app.config import settings
from app.models import *

from .locations import generate_locations

from .stations import generate_station_statuses, generate_stations

from .ext_ids import generate_external_id_types, generate_external_ids

from .sensors import generate_sensor_types, generate_sensors

from .measurments import generate_units, generate_parameters, generate_measurements

MODELS = (
    Measurement,
    Sensor,
    ExternalId,
    StationInfo,
    WeatherStation,
    MeasurementParameter,
    MeasurementUnit,
    SensorType,
    ExternalIdType,
    StationStatus,
    Region,
    Country,
)


def load_locations() -> dict:
    with open("data/locations.json", encoding="utf-8") as file:
        return json.load(file)


def load_stations(locations: dict) -> list[dict]:
    table = pq.read_table(
        "data/stations.parquet",
        filters=[
            ("country", "in", list(locations)),
        ],
    )

    return [
        station
        for station in table.to_pylist()
        if station["region"] is not None
    ]


def clear_data(session: Session) -> None:
    for model in MODELS:
        session.execute(delete(model))


def generate_data(session: Session, locations: dict, stations_data: list[dict]) -> None:
    fake = Faker("ru_RU")
    fake.seed_instance(42)

    regions = generate_locations(session, locations)
    statuses = generate_station_statuses(session)

    stations = generate_stations(
        session,
        stations_data,
        regions,
        statuses,
    )

    source_types = generate_external_id_types(
        session,
        stations_data,
    )
    generate_external_ids(
        session,
        stations_data,
        stations,
        source_types,
    )

    sensor_types = generate_sensor_types(session)
    generate_sensors(
        session,
        stations,
        sensor_types,
        fake,
    )

    units = generate_units(session)
    parameters = generate_parameters(session, units)
    generate_measurements(
        session,
        stations,
        parameters,
        fake,
    )


def main() -> None:
    locations = load_locations()
    stations_data = load_stations(locations)

    print(f"Всего станций: {len(stations_data)}")

    username = input("Логин: ")
    password = getpass("Пароль: ")

    url = settings.db_cfg.get_url(username, password)
    engine = create_engine(url)

    try:
        with Session(engine) as session:
            with session.begin():
                clear_data(session)
                generate_data(
                    session,
                    locations,
                    stations_data,
                )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
