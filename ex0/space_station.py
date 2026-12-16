from datetime import datetime
from pydantic import BaseModel, Field, ValidationError


class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0, le=100)
    oxygen_level: float = Field(ge=0, le=100)
    last_maintenance: datetime = Field(...)
    is_operational: bool = Field(default=True)
    notes: str | None = Field(default=None, max_length=200)


def station_status(station: SpaceStation) -> None:
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level:.1f}%")
    print(f"Oxygen: {station.oxygen_level:.1f}%")
    if station.is_operational:
        print("Status: Operational")
    else:
        print("Status: Not Operational")


def error_parser(error: ValidationError) -> str:
    errors: list[str] = []
    for err in error.errors():
        if "error, " in err["msg"]:
            errors.append(err["msg"].split(", ", 1)[1])
        else:
            errors.append(err["msg"])
    return "\n".join(errors)


def main() -> None:
    print("Space Station Data Validation")
    print("========================================")
    try:
        space_station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime(2026, 11, 12, 14, 30, 0),
            is_operational=True,
            notes="There are xenomorphs on board and infesting the bridge!"
        )
        print("Valid station created:")
        station_status(space_station)

    except ValidationError as e:
        print(error_parser(e))

    print("========================================")
    print("Expected validation error:")
    try:
        faulty_space_station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=20000,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime(2026, 11, 12, 14, 30, 0),
            is_operational=True,
            notes="There are xenomorphs on board and infesting the bridge!"
        )
        station_status(faulty_space_station)

    except ValidationError as e:
        print(error_parser(e))


if __name__ == "__main__":
    main()
