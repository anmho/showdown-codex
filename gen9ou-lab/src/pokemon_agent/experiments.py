"""Append battle outcomes and run metadata to a local JSONL ledger."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path


def record_battles(player, *, team_path: str, policy: str, server: str = "localhost", destination: str = "data/results.jsonl"):
    """Persist server-reported outcomes without credentials or private team data."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).isoformat()
    with path.open("a", encoding="utf-8") as results:
        for battle in player.battles.values():
            record = {
                "recorded_at": timestamp,
                "battle_tag": battle.battle_tag,
                "server": server,
                "format": battle.format,
                "team_file": str(team_path),
                "policy": policy,
                "opponent": battle.opponent_username,
                "won": battle.won,
                "turns": battle.turn,
                "rating_before": battle.rating_before,
                "rating_after": battle.rating,
            }
            results.write(json.dumps(record, separators=(",", ":")) + "\n")
