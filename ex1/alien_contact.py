from enum import Enum
from datetime import datetime
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    model_validator
)
from pydantic_core import InitErrorDetails


class ContactType(Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime = Field(...)
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType = Field(...)
    signal_strength: float = Field(ge=0, le=10)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = Field(default=False)

    @model_validator(mode="after")
    def validate_contact(self) -> "AlienContact":
        errors: list[InitErrorDetails] = []

        if not self.contact_id.startswith("AC"):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.contact_id,
                "ctx": {"error": ValueError(
                    "Contact ID must start with AC"
                )}
            })

        if (
            self.contact_type == ContactType.PHYSICAL
            and not self.is_verified
        ):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.is_verified,
                "ctx": {"error": ValueError(
                    "Physical contact reports must be verified"
                )}
            })

        if (
            self.contact_type == ContactType.TELEPATHIC
            and self.witness_count < 3
        ):
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.witness_count,
                "ctx": {"error": ValueError(
                    "Telepathic contact requires at least 3 witnesses"
                )}
            })

        if self.signal_strength > 7.0 and not self.message_received:
            errors.append({
                "type": "value_error",
                "loc": (),
                "input": self.message_received,
                "ctx": {"error": ValueError(
                    "Strong signals require a received message"
                )}
            })

        if errors:
            raise ValidationError.from_exception_data(
                "AlienContact",
                errors
            )

        return self


def error_parser(error: ValidationError) -> str:
    errors: list[str] = []
    for err in error.errors():
        if "error, " in err["msg"]:
            errors.append(err["msg"].split(", ", 1)[1])
        else:
            errors.append(err["msg"])
    return "\n".join(errors)


def display_contact(contact: AlienContact) -> None:
    print("Valid contact report:")
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength:.1f}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    print(f"Message: '{contact.message_received}'")
    print()


def main() -> None:
    print("Alien Contact Log Validation")
    print("======================================")
    try:
        alien_contact_1 = AlienContact(
            contact_id="AC_2024_001",
            timestamp=datetime(2026, 11, 12, 14, 30, 0),
            location="Area 51, Nevada",
            contact_type=ContactType.RADIO,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received="Greetings from Zeta Reticuli",
            is_verified=True
        )
        display_contact(alien_contact_1)

    except ValidationError as e:
        print(error_parser(e))

    print("======================================")
    print("Expected validation error:")

    try:
        alien_contact_2 = AlienContact(
            contact_id="XY_2024_001",
            timestamp=datetime(2026, 11, 12, 14, 30, 0),
            location="Area 51, Nevada",
            contact_type=ContactType.PHYSICAL,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received=None,
            is_verified=False
        )
        display_contact(alien_contact_2)

    except ValidationError as e:
        print(error_parser(e))


if __name__ == "__main__":
    main()
