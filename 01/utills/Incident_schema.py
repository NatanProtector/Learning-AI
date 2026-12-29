from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class Incident(BaseModel):
    """Structured incident details extracted from a report."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    title: str = Field(min_length=1)

    category: Literal[
        "database",
        "network",
        "application",
        "infrastructure",
        "other",
        "unknown"
    ]

    priority: Literal[
        "low",
        "medium",
        "high",
        "critical"
    ]

    summary: str = Field(min_length=1)

    affected_systems: list[str] = Field(description="Systems affected by the incident.")

    missing_information: list[str] = Field(
        description="Important details not provided in the incident report."
    )

    suggested_actions: list[str] = Field(
        description="Suggested next steps for investigating or resolving the incident."
    )

    confidence: Literal["low", "medium", "high"]


if __name__ == "__main__":
    schema = Incident.model_json_schema()

    print(schema)