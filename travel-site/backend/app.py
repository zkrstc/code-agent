from __future__ import annotations

from flask import Flask, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DESTINATIONS = [
    {"id": 1, "name": "Hangzhou", "budget": "mid", "days": 3, "highlight": "West Lake and tea culture"},
    {"id": 2, "name": "Chengdu", "budget": "low", "days": 2, "highlight": "Pandas and hotpot"},
    {"id": 3, "name": "Sanya", "budget": "high", "days": 4, "highlight": "Beach and resort"},
]


@app.get("/api/health")
def health() -> tuple[dict, int]:
    return {"status": "ok"}, 200


@app.get("/api/destinations")
def list_destinations() -> tuple[dict, int]:
    budget = request.args.get("budget", "").strip().lower()
    items = [x for x in DESTINATIONS if not budget or x["budget"] == budget]
    return {"items": items, "total": len(items)}, 200


@app.get("/api/destinations/<int:destination_id>")
def get_destination(destination_id: int) -> tuple[dict, int]:
    item = next((x for x in DESTINATIONS if x["id"] == destination_id), None)
    if item is None:
        return {"error": "destination not found"}, 404
    return item, 200


@app.get("/api/recommendations")
def recommendations() -> tuple[dict, int]:
    budget = request.args.get("budget", "").strip().lower()
    days_raw = request.args.get("days", "").strip()

    if budget not in {"low", "mid", "high"}:
        return {"error": "budget must be one of: low, mid, high"}, 400

    try:
        days = int(days_raw)
    except ValueError:
        return {"error": "days must be an integer"}, 400

    if days <= 0:
        return {"error": "days must be greater than 0"}, 400

    matched = [x for x in DESTINATIONS if x["budget"] == budget and x["days"] <= days]
    if not matched:
        matched = [x for x in DESTINATIONS if x["budget"] == budget]

    return {"budget": budget, "days": days, "recommendations": matched, "count": len(matched)}, 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
