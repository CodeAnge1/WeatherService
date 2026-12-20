from sqlalchemy.orm import Session

from app.models import ExternalId, ExternalIdType, WeatherStation


def generate_external_id_types(session: Session, stations_data: list[dict]) -> dict[str, ExternalIdType]:
    names = {"meteostat"}
    for data in stations_data:
        for name, code in data["identifiers"] or []:
            if code:
                names.add(name)

    source_types = {}
    for name in sorted(names):
        source_type = ExternalIdType(
            name=name.upper(),
            description=f"Идентификатор станции в системе {name.upper()}",
        )
        session.add(source_type)
        source_types[name] = source_type

    return source_types


def generate_external_ids(
        session: Session,
        stations_data: list[dict],
        stations: dict[str, WeatherStation],
        source_types: dict[str, ExternalIdType]
    ) -> None:
    used_codes = set()

    for data in stations_data:
        station = stations[data["id"]]

        identifiers = [
            ("meteostat", data["id"]),
            *(data["identifiers"] or []),
        ]

        for name, code in identifiers:
            if code and (name, code) not in used_codes:
                external_id = ExternalId(
                    station=station,
                    source_type=source_types[name],
                    code=code,
                )
                session.add(external_id)
                used_codes.add((name, code))
