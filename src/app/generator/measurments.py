from datetime import datetime, timedelta, UTC
from math import cos, pi

from tqdm import tqdm
from faker import Faker
from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.models import (
    Measurement,
    MeasurementParameter,
    MeasurementUnit,
    WeatherStation,
)

UNITS = {
    "Градус Цельсия": "°C",
    "Процент": "%",
    "Гектопаскаль": "гПа",
    "Метр в секунду": "м/с",
    "Миллиметр": "мм",
}

PARAMETERS = {
    "Температура воздуха": "Градус Цельсия",
    "Относительная влажность": "Процент",
    "Атмосферное давление": "Гектопаскаль",
    "Скорость ветра": "Метр в секунду",
    "Количество осадков": "Миллиметр",
}

START_DATE = datetime(2026, 1, 1, tzinfo=UTC)

MEASUREMENT_DAYS = 365
MEASUREMENT_INTERVAL = 4


def generate_temperature(station: WeatherStation, measured_at: datetime, day_noise: float, fake: Faker) -> float:
    day_of_year = measured_at.timetuple().tm_yday
    days_in_year = 365.25
    
    local_hour = (measured_at.hour + station.longitude / 15) % 24
    mean = (
        14
        - (abs(station.latitude) - 45) * 0.8
        - station.altitude * 0.0065
    )
    year_cycle = 23 * cos(
        2 * pi * (day_of_year - 200) / days_in_year
    )
    day_cycle = 4 * cos(
        2 * pi * (local_hour - 15) / 24
    )

    hour_noise = fake.random.uniform(-1, 1)

    temperature = mean + year_cycle + day_cycle + day_noise + hour_noise

    return temperature


def generate_units(session: Session) -> dict[str, MeasurementUnit]:
    units = {}
    for name, symbol in UNITS.items():
        unit = MeasurementUnit(
            name=name,
            symbol=symbol,
        )
        session.add(unit)
        units[name] = unit
    return units


def generate_parameters(session: Session, units: dict[str, MeasurementUnit]) -> dict[str, MeasurementParameter]:
    parameters = {}
    for name, unit_name in PARAMETERS.items():
        parameter = MeasurementParameter(
            name=name,
            unit=units[unit_name],
        )
        session.add(parameter)
        parameters[name] = parameter
    session.flush()
    return parameters


def generate_values(station: WeatherStation, measured_at: datetime, day_noise: float, fake: Faker) -> dict[str, float]:

    temperature = generate_temperature(station, measured_at, day_noise, fake)

    humidity = fake.random.uniform(35, 100)

    pressure = (
        1013.25 * (1 - 0.0000225577 * station.altitude) ** 5.25588
        + fake.random.uniform(-10, 10)
    )

    wind_speed = fake.random.uniform(0, 25)

    precipitation = 0.0

    if fake.boolean(chance_of_getting_true=10):
        precipitation = fake.random.uniform(0.1, 10)

    return {
        "Температура воздуха": round(temperature, 1),
        "Относительная влажность": round(humidity, 1),
        "Атмосферное давление": round(pressure, 1),
        "Скорость ветра": round(wind_speed, 1),
        "Количество осадков": round(precipitation, 1),
    }


def generate_measurements(session: Session, stations: dict[str, WeatherStation], parameters: dict[str, MeasurementParameter], fake: Faker) -> None:
    for station in tqdm(stations.values()):
        measurements = []
        day_noise = 0.0
        for day in range(MEASUREMENT_DAYS):
            day_noise += fake.random.uniform(-2, 2)
            day_noise = max(-5, min(5, day_noise))

            for hour in range(0, 24, MEASUREMENT_INTERVAL):
                measured_at = START_DATE + timedelta(days=day, hours=hour)
                values = generate_values(
                    station,
                    measured_at,
                    day_noise,
                    fake,
                )
                for name, value in values.items():
                    measurements.append({
                        "station_id": station.id,
                        "parameter_id": parameters[name].id,
                        "measured_at": measured_at,
                        "value": value,
                    })
        session.execute(insert(Measurement), measurements)