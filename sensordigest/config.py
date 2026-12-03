"""Configuration: built-in defaults, optionally overridden by a JSON file and env vars."""

import json
import os
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass
class Config:
    # physically possible sensor range - anything outside = sensor fault (e.g. -999)
    valid_temp_min: float = -40.0
    valid_temp_max: float = 85.0
    valid_humidity_min: float = 0.0
    valid_humidity_max: float = 100.0

    # business thresholds - values above these raise a warning
    temp_alert_max: float = 30.0
    humidity_alert_max: float = 70.0

    # no data for longer than this = device was probably offline
    max_gap_minutes: float = 15.0

    # optional Discord/Slack webhook; env var SENSORDIGEST_WEBHOOK wins over the file
    webhook_url: str = ""


def load_config(path: str | None) -> Config:
    cfg = Config()
    if path:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        known = {f.name for f in fields(Config)}
        unknown = set(data) - known
        if unknown:
            raise ValueError(f"Unknown config keys: {', '.join(sorted(unknown))}")
        for key, value in data.items():
            setattr(cfg, key, value)

    cfg.webhook_url = os.getenv("SENSORDIGEST_WEBHOOK", cfg.webhook_url)
    return cfg
