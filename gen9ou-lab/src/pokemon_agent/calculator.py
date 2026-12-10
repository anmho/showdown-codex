"""Gen 9 damage estimates exposed as an agent tool call."""

from __future__ import annotations

from typing import Any

from poke_env.calc.damage_calc_gen9 import calculate_damage


def calculate_battle_move(battle, move_id: str) -> dict[str, Any]:
    """Estimate a legal move's damage using current structured battle state."""
    attacker = battle.active_pokemon
    defender = battle.opponent_active_pokemon
    if attacker is None or defender is None:
        raise ValueError("Both active Pokémon must be known to calculate damage")

    move = next((candidate for candidate in battle.available_moves if candidate.id == move_id), None)
    if move is None:
        raise ValueError(f"Move {move_id!r} is not currently available")

    minimum, maximum = calculate_damage(
        attacker.identifier(battle.player_role),
        defender.identifier(battle.opponent_role),
        move,
        battle,
    )
    mean_damage = (minimum + maximum) / 2
    accuracy = float(move.accuracy) if move.accuracy else 1.0
    denominator = defender.max_hp or 1
    return {
        "move": move.id,
        "format": "gen9ou",
        "damage_range": [minimum, maximum],
        "mean_damage": mean_damage,
        "accuracy": accuracy,
        "accuracy_adjusted_mean_damage": mean_damage * accuracy,
        "mean_percent_target_hp": round(100 * mean_damage / denominator, 2),
        "target_hp_fraction": defender.current_hp_fraction,
        "estimated_ko": minimum >= defender.current_hp,
        "estimate_only": True,
        "note": "Uses poke-env's Gen 9 damage calculator; some edge cases may differ from Showdown.",
    }
