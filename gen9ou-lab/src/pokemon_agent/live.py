"""Official Pokémon Showdown connection helpers."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from poke_env import AccountConfiguration, ServerConfiguration, ShowdownServerConfiguration

from pokemon_agent.players import CalculatorPlayer


def load_team(path: str) -> str:
    team_path = Path(path).expanduser()
    if not team_path.is_absolute():
        team_path = Path.cwd() / team_path
    if not team_path.is_file():
        raise FileNotFoundError(f"Team file not found: {team_path}")
    return team_path.read_text(encoding="utf-8").strip()


POKEAGENT = ServerConfiguration(
    "wss://battling.pokeagentchallenge.com/showdown/websocket",
    "https://battling.pokeagentchallenge.com/action.php?",
)


def make_live_player(team_path: str | None = None, model_path: str | None = None, *, server="showdown"):
    configuration, prefix = {
        "showdown": (ShowdownServerConfiguration, "PS"),
        "pokeagent": (POKEAGENT, "POKEAGENT"),
    }[server]
    load_dotenv()
    username = os.getenv(f"{prefix}_USERNAME", "").strip()
    password = os.getenv(f"{prefix}_PASSWORD", "")
    if not username or not password:
        raise RuntimeError(f"Set {prefix}_USERNAME and {prefix}_PASSWORD in .env for the dedicated agent account.")

    selected_team = team_path or os.getenv("PS_TEAM", "teams/standard_balance.txt")
    common = dict(
        account_configuration=AccountConfiguration(username, password),
        battle_format="gen9ou",
        server_configuration=configuration,
        team=load_team(selected_team),
        start_timer_on_battle_start=True,
        max_concurrent_battles=1,
        save_replays=True,
    )
    if model_path:
        from stable_baselines3 import PPO

        from pokemon_agent.train import PPOPlayer

        model = PPO.load(model_path, device="cpu")
        return PPOPlayer(policy=model.policy, **common)
    return CalculatorPlayer(**common)
