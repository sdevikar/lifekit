"""Load the items pipeline config from items.toml."""
from __future__ import annotations

import tomllib
from pathlib import Path

_CONFIG = Path(__file__).with_name("items.toml")


def load_items_config(path: Path | None = None) -> dict:
    with (path or _CONFIG).open("rb") as f:
        return tomllib.load(f)


if __name__ == "__main__":
    print(load_items_config())