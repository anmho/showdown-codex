"""Gymnasium environment backed by poke-env's Showdown simulator."""

from __future__ import annotations

import numpy as np
from gymnasium.spaces import Box
from poke_env.battle import AbstractBattle
from poke_env.environment import SingleAgentWrapper, SinglesEnv
from poke_env.player import SimpleHeuristicsPlayer
from stable_baselines3.common.monitor import Monitor

from pokemon_agent.players import embed_ou_battle


N_FEATURES = 31
OU_FORMAT = "gen9ou"


class OUSinglesEnv(SinglesEnv):
    """Singles environment with a compact observation and terminal-verifiable reward."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.observation_spaces = {
            agent: Box(low=-1.0, high=4.0, shape=(N_FEATURES,), dtype=np.float32)
            for agent in self.possible_agents
        }

    @classmethod
    def create_env(cls, team: str, opponent_team: str | None = None):
        env = cls(battle_format=OU_FORMAT, team=team, log_level=40, open_timeout=None)
        opponent = SimpleHeuristicsPlayer(
            battle_format=OU_FORMAT,
            team=opponent_team or team,
            start_listening=False,
        )
        return Monitor(SingleAgentWrapper(env, opponent))

    def embed_battle(self, battle: AbstractBattle) -> np.ndarray:
        return embed_ou_battle(battle)

    def calc_reward(self, battle: AbstractBattle) -> float:
        # The terminal win/loss is an environment-verified outcome. Shaping keeps
        # sparse wins learnable while preserving the final outcome as the strongest signal.
        return self.reward_computing_helper(
            battle,
            fainted_value=2.0,
            hp_value=1.0,
            status_value=0.25,
            victory_value=10.0,
        )
