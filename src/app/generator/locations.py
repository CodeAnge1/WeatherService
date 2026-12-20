from sqlalchemy.orm import Session

from app.models import Country, Region


def generate_locations(session: Session, locations: dict) -> dict[tuple[str, str], Region]:
    regions = {}
    for country_code, data in locations.items():
        country = Country(
            name=data["name"],
            international_code=country_code,
        )
        session.add(country)

        for region_code, region_name in data["regions"].items():
            region = Region(
                name=region_name,
                country=country,
            )
            session.add(region)

            regions[country_code, region_code] = region
    return regions
