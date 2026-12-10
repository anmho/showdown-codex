"""Baseline players for local experiments and live Gen 9 OU matches."""

from __future__ import annotations

from poke_env.battle import AbstractBattle
from poke_env.data import GenData
from poke_env.player import DefaultBattleOrder, Player

from pokemon_agent.agent_tools import dispatch_tool_call


class CalculatorPlayer(Player):
    """Choose a legal action using a calculator-ranked, explainable heuristic."""

    def choose_move(self, battle: AbstractBattle):
        if battle.wait:
            return DefaultBattleOrder()
        if battle.available_moves:
            target = battle.opponent_active_pokemon
            chart = GenData.from_gen(9).type_chart

            def score(move):
                if not move.base_power:
                    # Status moves are useful but need policy-aware scoring later.
                    return -1.0
                try:
                    result = dispatch_tool_call(
                        "pokemon_calculator", {"move_id": move.id}, battle=battle
                    )
                    return result["accuracy_adjusted_mean_damage"]
                except (AssertionError, KeyError, ValueError):
                    effectiveness = move.type.damage_multiplier(
                        *(target.types if target else ()), type_chart=chart
                    )
                    return float(move.base_power) * effectiveness

            return self.create_order(max(battle.available_moves, key=score))

        if battle.available_switches:
            # Switch away from a fainted/forced active Pokémon using legal choices.
            return self.create_order(battle.available_switches[0])
        return DefaultBattleOrder()


def embed_ou_battle(battle: AbstractBattle):
    """Compact battle vector shared by the environment and trained live policy."""
    import numpy as np

    move_power = np.full(4, -1.0, dtype=np.float32)
    move_effectiveness = np.ones(4, dtype=np.float32)
    target = battle.opponent_active_pokemon
    type_chart = GenData.from_gen(9).type_chart
    for index, move in enumerate(battle.available_moves[:4]):
        move_power[index] = float(move.base_power or 0) / 100
        if target:
            move_effectiveness[index] = move.type.damage_multiplier(
                target.type_1,
                target.type_2,
                type_chart=type_chart,
            )
    switch_hp = np.full(6, -1.0, dtype=np.float32)
    switch_attack = np.full(6, -1.0, dtype=np.float32)
    for index, pokemon in enumerate(battle.available_switches[:6]):
        switch_hp[index] = pokemon.current_hp_fraction
        if target:
            estimates = []
            for move in pokemon.moves.values():
                if not move.base_power:
                    continue
                effectiveness = move.type.damage_multiplier(
                    target.type_1, target.type_2, type_chart=type_chart
                )
                stab = 1.5 if move.type in pokemon.types else 1.0
                accuracy = float(move.accuracy) if move.accuracy else 1.0
                estimates.append(move.base_power * effectiveness * stab * accuracy / 100)
            switch_attack[index] = max(estimates, default=0.0)
    own_hp = battle.active_pokemon.current_hp_fraction if battle.active_pokemon else 0.0
    opp_hp = target.current_hp_fraction if target else 0.0
    own_fainted = sum(mon.fainted for mon in battle.team.values()) / 6
    opp_fainted = sum(mon.fainted for mon in battle.opponent_team.values()) / 6
    own_status = float(bool(battle.active_pokemon and battle.active_pokemon.status))
    opp_status = float(bool(target and target.status))
    own_boosts = battle.active_pokemon.boosts if battle.active_pokemon else {}
    stages = [own_boosts.get(stat, 0) / 6 for stat in ("atk", "def", "spa", "spd", "spe")]
    return np.asarray(
        [
            *move_power,
            *move_effectiveness,
            *switch_hp,
            *switch_attack,
            own_hp,
            opp_hp,
            own_fainted,
            opp_fainted,
            own_status,
            opp_status,
            *stages,
        ],
        dtype=np.float32,
    )
