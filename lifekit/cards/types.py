"""Load the card type definitions from card_types.toml."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, get_args

from pydantic import BaseModel, Field, ValidationError, field_validator

_CONFIG = Path(__file__).with_name("card_types.toml")

CARD_TYPES = ("insight", "practice", "habit", "reflect", "question")

Stance = Literal["author_instructs", "author_states", "inferred"]
ActivityTypes = ("practice", "habit", "reflect")


class InsightContent(BaseModel):
    body: str = Field(..., max_length=10_000)
    why_it_matters: str


class PracticeContent(BaseModel):
    purpose: str
    steps: list[str]

    @field_validator("steps")
    @classmethod
    def _steps_range(cls, v):
        if not (1 <= len(v) <= 12):
            raise ValueError("1 to 12 items")
        return v


class HabitContent(BaseModel):
    behavior: str
    cadence: Literal["daily", "weekly"]
    how_to_start: str


class ReflectContent(BaseModel):
    prompt: str
    followups: list[str] = Field(default_factory=list, max_length=3)


class QuestionContent(BaseModel):
    question: str
    author_answer: str


_CONTENT_MODELS = {
    "insight": InsightContent,
    "practice": PracticeContent,
    "habit": HabitContent,
    "reflect": ReflectContent,
    "question": QuestionContent,
}

KIND_TO_CARD_TYPE = {
    "idea": "insight",
    "rule": "insight",
    "pitfall": "insight",
    "term": "insight",
    "exercise": "practice",
    "template": "practice",
    "habit": "habit",
    "prompt": "reflect",
}


@dataclass(frozen=True)
class TypeSpec:
    purpose: str
    item_kinds: tuple[str, ...]
    allowed_stances: tuple[str, ...]
    comment_hint: str
    coach_instruction: str


def _load_raw(path: Path | None = None) -> dict:
    with (path or _CONFIG).open("rb") as f:
        return tomllib.load(f)


def load_card_types(path: Path | None = None) -> dict:
    data = _load_raw(path)
    # Import-time check: TOML tables must equal the model set.
    if set(data.keys()) != set(CARD_TYPES):
        raise ValueError(
            f"TOML tables {sorted(data.keys())} != model set {list(CARD_TYPES)}"
        )
    return data


def card_type_names() -> tuple[str, ...]:
    return CARD_TYPES


def spec(card_type: str, path: Path | None = None) -> TypeSpec:
    data = load_card_types(path)
    if card_type not in data:
        raise ValueError(f"unknown card type: {card_type}")
    t = data[card_type]
    return TypeSpec(
        purpose=t["purpose"],
        item_kinds=tuple(t.get("item_kinds", [])),
        allowed_stances=tuple(t.get("allowed_stances", [])),
        comment_hint=t["comment_hint"],
        coach_instruction=t["coach_instruction"],
    )


def content_model(card_type: str):
    if card_type not in _CONTENT_MODELS:
        raise ValueError(f"unknown card type: {card_type}; allowed: {list(CARD_TYPES)}")
    return _CONTENT_MODELS[card_type]


def card_type_for(item_kind: str) -> str | None:
    return KIND_TO_CARD_TYPE.get(item_kind)


class CardValidationError(Exception):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


def validate_card(card_type, title, quote, stance, content) -> None:
    errors: list[str] = []
    if card_type not in CARD_TYPES:
        errors.append(
            f"unknown card type {card_type!r}; allowed: {', '.join(CARD_TYPES)}"
        )
        raise CardValidationError(errors)
    if not title or len(title) > 80:
        errors.append("title too long" if title else "title required")
    if not quote:
        errors.append("quote required")
    allowed_stances = {"author_instructs", "author_states", "inferred"}
    if stance not in allowed_stances:
        errors.append(f"unknown stance {stance!r}")
    s = spec(card_type)
    if stance not in s.allowed_stances:
        if card_type in ActivityTypes and stance != "author_instructs":
            errors.append("activities need an author instruction")
        elif card_type == "question" and stance != "inferred":
            errors.append("question must be inferred")
        elif card_type == "insight" and stance not in ("author_states", "author_instructs"):
            errors.append("invalid stance for insight")
    # content validation
    model = content_model(card_type)
    try:
        model.model_validate(content or {})
    except ValidationError as e:
        for err in e.errors():
            loc = ".".join(str(x) for x in err.get("loc", ()))
            msg = err.get("msg", "invalid")
            if msg.startswith("Value error, "):
                msg = msg[len("Value error, "):]
            errors.append(f"{loc}: {msg}" if loc else msg)
    # insight body word count
    if card_type == "insight" and isinstance(content, dict) and "body" in content:
        if len(str(content["body"]).split()) > 80:
            errors.append("body: at most 80 words")
    if errors:
        raise CardValidationError(errors)


def source_label(stance: str) -> str:
    if stance == "inferred":
        return "LifeKit question"
    return "From the book"


if __name__ == "__main__":
    print(load_card_types())