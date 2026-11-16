from pydantic import BaseModel, Field
from datetime import datetime


class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0, le=100)
    oxygen_level: float = Field(ge=0, le=100)
    last_maintanance: datetime
    is_operational: bool = Field(default=True)
    notes: str | None = Field(max_length=200)


def station_status(station: SpaceStation) -> None:
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level:.1}%")
    print(f"Oxygen: {station.oxygen_level:.1}%")
    if station.is_operational:
        print("Status: Operational")
    else:
        print("Status: Not Operational")


def error_parser(error: str) -> str:
    for line in error.splitlines():
        if "Input should" in line:
            return line.split("[type=")[0].strip()
    return "Unknown validation error"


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
            last_maintanance=datetime(2026, 11, 12, 14, 30, 0),
            is_operational=True,
            notes="There are xenomorphs on board and infesting the bridge!"
        )
        station_status(space_station)
    except Exception as e:
        print(error_parser(str(e)))
    print()
    print("========================================")
    print("Expected validation error:")
    try:
        faulty_space_station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=20000,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintanance=datetime(2026, 11, 12, 14, 30, 0),
            is_operational=True,
            notes="There are xenomorphs on board and infesting the bridge!"
        )
        station_status(faulty_space_station)
    except Exception as e:
        print(error_parser(str(e)))
    return


if __name__ == "__main__":
    main()
