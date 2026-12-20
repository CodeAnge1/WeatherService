from sqlalchemy.orm import Session

from app.models import Region, StationInfo, StationStatus, WeatherStation


STATION_STATUSES = [
    "Работает",
    "На обслуживании",
    "Не работает",
]


def generate_station_statuses(session: Session) -> dict[str, StationStatus]:
    statuses = {}
    for name in STATION_STATUSES:
        status = StationStatus(name=name)
        session.add(status)
        statuses[name] = status
    return statuses


def generate_stations(
        session: Session,
        stations_data: list[dict],
        regions: dict[tuple[str, str], Region],
        statuses: dict[str, StationStatus]
    ) -> dict[str, WeatherStation]:
    stations = {}

    for data in stations_data:
        station = WeatherStation(
            name=data["name"],
            latitude=data["latitude"],
            longitude=data["longitude"],
            altitude=data["elevation"],
            region=regions[data["country"], data["region"]],
            status=statuses["Работает"],
        )

        station.info = StationInfo(
            description=(
                f"Метеостанция {data['name']}. Часовой пояс: {data['timezone']}."
            ),
        )
        session.add(station)
        stations[data["id"]] = station
    return stations
