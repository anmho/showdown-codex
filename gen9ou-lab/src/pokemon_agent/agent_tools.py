"""A minimal JSON tool-call surface for calculator-using agents."""

from __future__ import annotations

from typing import Any

from pokemon_agent.calculator import calculate_battle_move

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "pokemon_calculator",
            "description": (
                "Estimate the damage range for one of the currently legal moves "
                "using the current Gen 9 OU battle state."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "move_id": {"type": "string", "description": "Showdown move id, such as earthquake"},
                },
                "required": ["move_id"],
                "additionalProperties": False,
            },
        },
    }
]


def dispatch_tool_call(name: str, arguments: dict[str, Any], *, battle=None) -> dict[str, Any]:
    """Execute one supported tool call by name."""
    if name != "pokemon_calculator":
        raise ValueError(f"Unknown tool: {name}")
    if battle is None:
        raise ValueError("pokemon_calculator needs the current battle state")
    return calculate_battle_move(battle, arguments["move_id"])
