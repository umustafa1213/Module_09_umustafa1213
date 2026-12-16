from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError, model_validator
from typing import Any


class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank = Field(...)
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = Field(default=True)


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime = Field(...)
    duration_days: int = Field(ge=1, le=3650)
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def validate_mission(self) -> "SpaceMission":
        errors: list[dict[str, Any]] = []

        if not self.mission_id.startswith("M"):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.mission_id,
                "ctx": {"error": ValueError(
                    "Mission ID must start with M"
                )}
            })

        if not any(
            member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
            for member in self.crew
        ):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.crew,
                "ctx": {"error": ValueError(
                    "Mission must have at least one Commander or Captain"
                )}
            })

        if self.duration_days > 365:
            experienced = sum(
                member.years_experience >= 5 for member in self.crew
            )
            if experienced < len(self.crew) / 2:
                errors.append({
                    "type": "value_error",
                    "loc": (),
                    "input": self.crew,
                    "ctx": {"error": ValueError(
                        "Long missions require at least 50% experienced crew"
                    )}
                })

        if not all(member.is_active for member in self.crew):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.crew,
                "ctx": {"error": ValueError(
                    "All crew members must be active"
                )}
            })

        if errors:
            raise ValidationError.from_exception_data(
                "SpaceMission",
                errors
            )

        return self


def display_mission(mission: SpaceMission) -> None:
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions:.1f}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        print(
            f"- {member.name} ({member.rank.value}) - "
            f"{member.specialization}"
        )


def error_parser(error: ValidationError) -> str:
    errors: list[str] = []
    for err in error.errors():
        if "error, " in err["msg"]:
            errors.append(err["msg"].split(", ", 1)[1])
        else:
            errors.append(err["msg"])
    return "\n".join(errors)


def main() -> None:
    print("Space Mission Crew Validation")
    print("=========================================")

    try:
        mission_1 = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2026, 11, 15),
            duration_days=900,
            crew=[
                CrewMember(
                    member_id="C001",
                    name="Sarah Connor",
                    rank=Rank.COMMANDER,
                    age=35,
                    specialization="Mission Command",
                    years_experience=12
                ),
                CrewMember(
                    member_id="C002",
                    name="John Smith",
                    rank=Rank.LIEUTENANT,
                    age=30,
                    specialization="Navigation",
                    years_experience=6
                ),
                CrewMember(
                    member_id="C003",
                    name="Alice Johnson",
                    rank=Rank.OFFICER,
                    age=28,
                    specialization="Engineering",
                    years_experience=2
                )
            ],
            budget_millions=2500.0
        )
        display_mission(mission_1)

    except ValidationError as e:
        print(error_parser(e))

    print("=========================================")

    try:
        mission_2 = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2026, 11, 15),
            duration_days=180,
            crew=[
                CrewMember(
                    member_id="C001",
                    name="Sarah Connor",
                    rank=Rank.OFFICER,
                    age=35,
                    specialization="Mission Command",
                    years_experience=12
                ),
                CrewMember(
                    member_id="C002",
                    name="John Smith",
                    rank=Rank.LIEUTENANT,
                    age=30,
                    specialization="Navigation",
                    years_experience=6
                )
            ],
            budget_millions=2500.0
        )
        display_mission(mission_2)

    except ValidationError as e:
        print("Expected validation error:")
        print(error_parser(e))


if __name__ == "__main__":
    main()
