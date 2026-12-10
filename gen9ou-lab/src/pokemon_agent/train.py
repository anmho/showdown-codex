"""PPO baseline training on local Gen 9 OU simulator battles."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from poke_env.environment import SinglesEnv
from poke_env.player import DefaultBattleOrder, Player
from stable_baselines3 import PPO
from stable_baselines3.common.policies import ActorCriticPolicy
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
from stable_baselines3.common.vec_env import DummyVecEnv

from pokemon_agent.env import N_FEATURES, OUSinglesEnv
from pokemon_agent.live import load_team
from pokemon_agent.players import embed_ou_battle


class ObservationExtractor(BaseFeaturesExtractor):
    def __init__(self, observation_space):
        super().__init__(observation_space, features_dim=N_FEATURES)

    def forward(self, observations):
        return observations["observation"]


class MaskedActorCriticPolicy(ActorCriticPolicy):
    """Masked policy; illegal Showdown actions receive zero probability."""

    def __init__(self, *args, **kwargs):
        super().__init__(
            *args,
            **kwargs,
            net_arch=dict(pi=[128, 128], vf=[128, 128]),
            features_extractor_class=ObservationExtractor,
        )
        self._action_mask = None

    def forward(self, obs, deterministic=False):
        self._action_mask = obs["action_mask"]
        return super().forward(obs, deterministic)

    def evaluate_actions(self, obs, actions):
        self._action_mask = obs["action_mask"]
        return super().evaluate_actions(obs, actions)

    def _get_action_dist_from_latent(self, latent_pi):
        logits = self.action_net(latent_pi)
        mask = torch.where(self._action_mask == 1, 0.0, float("-inf"))
        return self.action_dist.proba_distribution(logits + mask)


class PPOPlayer(Player):
    """Play a trained masked PPO policy through the regular Showdown client."""

    def __init__(self, policy, **kwargs):
        super().__init__(**kwargs)
        self.policy = policy

    def choose_move(self, battle):
        if battle.wait:
            return DefaultBattleOrder()
        observation = embed_ou_battle(battle)
        mask = np.asarray(SinglesEnv.get_action_mask(battle), dtype=np.int8)
        obs = {
            "observation": torch.as_tensor(observation, device=self.policy.device).unsqueeze(0),
            "action_mask": torch.as_tensor(mask, device=self.policy.device).unsqueeze(0),
        }
        with torch.no_grad():
            action, _, _ = self.policy.forward(obs, deterministic=True)
        return SinglesEnv.action_to_order(int(action.cpu().numpy()[0]), battle)


def train(team_path: str, timesteps: int, output: str) -> None:
    team = load_team(team_path)
    env = DummyVecEnv([lambda: OUSinglesEnv.create_env(team)])
    model = PPO(
        MaskedActorCriticPolicy,
        env,
        learning_rate=3e-4,
        n_steps=1024,
        batch_size=128,
        gamma=0.99,
        ent_coef=0.01,
        device="auto",
        verbose=1,
        tensorboard_log="runs/tensorboard",
    )
    model.learn(total_timesteps=timesteps)
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    model.save(destination)
    env.close()
