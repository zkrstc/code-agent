from __future__ import annotations

import json
from typing import Any


def format_sse(event_name: str, payload: dict[str, Any]) -> str:
    payload_text = json.dumps(payload, ensure_ascii=False)
    return f"event: {event_name}\ndata: {payload_text}\n\n"
