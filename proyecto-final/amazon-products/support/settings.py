"""Load and validate the model configuration."""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config.json"


class Settings(BaseModel):
    """Embedding model, batch size and device read from config.json."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    model_name: str = Field(min_length=1)
    batch_size: int = Field(gt=0, strict=True)
    device: str = Field(min_length=1)

    @field_validator("model_name", "device")
    @classmethod
    def reject_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Value must not be blank")
        return value


def load_settings(path: Path = DEFAULT_CONFIG) -> Settings:
    """Read the JSON file and return validated settings."""
    try:
        with path.open(encoding="utf-8") as source:
            raw = json.load(source)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path.name}: {error}") from error
    if not isinstance(raw, dict):
        raise ValueError("config.json must contain a JSON object")
    try:
        return Settings.model_validate(raw)
    except ValidationError as error:
        raise ValueError(f"Invalid configuration: {error}") from error
