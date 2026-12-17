from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

Category = Literal[
    "network",
    "hardware",
    "software",
    "account",
    "security",
    "other",
]


class TicketClassification(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    category: Category

    summary: str = Field(description="A concise description of the issue.")

    affected_users: int | None = Field(
        description=(
            "Number of users explicitly reported to be affected. Null if unknown."
        )
    )

    needs_clarification: bool

    @field_validator("summary")
    @classmethod
    def validate_summary(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Summary cannot be empty.")

        if len(value) > 200:
            raise ValueError("Summary is too long.")

        return value

    @field_validator("affected_users")
    @classmethod
    def validate_affected_users(
        cls,
        value: int | None,
    ) -> int | None:

        if value is not None and value < 0:
            raise ValueError("Affected users cannot be negative.")

        return value
