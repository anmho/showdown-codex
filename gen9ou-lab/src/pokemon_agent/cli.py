"""Command line entry points for baseline, RL, calculator tools, and live play."""

from __future__ import annotations

import argparse
import asyncio
import json
import os

from pokemon_agent.agent_tools import TOOL_SCHEMAS
from pokemon_agent.experiments import record_battles
from pokemon_agent.live import make_live_player
from pokemon_agent.players import CalculatorPlayer
from poke_env.player import SimpleHeuristicsPlayer


def main() -> None:
    parser = argparse.ArgumentParser(prog="showdown-agent")
    commands = parser.add_subparsers(dest="command", required=True)

    baseline = commands.add_parser("baseline", help="Evaluate the heuristic against a local OU baseline")
    baseline.add_argument("--team", default="teams/standard_balance.txt")
    baseline.add_argument("--battles", type=int, default=1)

    live = commands.add_parser("live", help="Play Gen 9 OU on the official Showdown server")
    live_modes = live.add_subparsers(dest="mode", required=True)
    ladder = live_modes.add_parser("ladder")
    ladder.add_argument("--server", choices=("showdown", "pokeagent"), default="showdown")
    ladder.add_argument("--games", type=int, default=1)
    ladder.add_argument("--team", default=None)
    ladder.add_argument("--model", default=None)
    challenge = live_modes.add_parser("challenge")
    challenge.add_argument("username")
    challenge.add_argument("--team", default=None)
    challenge.add_argument("--model", default=None)
    accept = live_modes.add_parser("accept")
    accept.add_argument("--from-user", default=None)
    accept.add_argument("--games", type=int, default=1)
    accept.add_argument("--team", default=None)
    accept.add_argument("--model", default=None)

    train_parser = commands.add_parser("train", help="Train the PPO baseline (requires the rl extra)")
    train_parser.add_argument("--team", default="teams/standard_balance.txt")
    train_parser.add_argument("--timesteps", type=int, default=100_000)
    train_parser.add_argument("--output", default="models/ou-ppo")

    commands.add_parser("tools", help="Print calculator tool-call schema")

    args = parser.parse_args()
    if args.command == "tools":
        print(json.dumps(TOOL_SCHEMAS, indent=2))
    elif args.command == "baseline":
        asyncio.run(_run_baseline(args.team, args.battles))
    elif args.command == "live":
        asyncio.run(_run_live(args))
    elif args.command == "train":
        from pokemon_agent.train import train

        train(args.team, args.timesteps, args.output)


async def _run_baseline(team_path: str, battles: int) -> None:
    from pokemon_agent.live import load_team

    team = load_team(team_path)
    first = CalculatorPlayer(battle_format="gen9ou", team=team)
    second = SimpleHeuristicsPlayer(battle_format="gen9ou", team=team)
    await first.battle_against(second, n_battles=battles)
    record_battles(first, team_path=team_path, policy="calculator-baseline")
    print(f"{first.username}: {first.n_won_battles}/{first.n_finished_battles} wins")


async def _run_live(args) -> None:
    server = getattr(args, "server", "showdown")
    player = make_live_player(args.team, args.model, server=server)
    if args.mode == "ladder":
        await player.ladder(args.games)
    elif args.mode == "challenge":
        await player.send_challenges(args.username, n_challenges=1)
    elif args.mode == "accept":
        await player.accept_challenges(args.from_user, args.games)
    record_battles(
        player,
        team_path=args.team or os.getenv("PS_TEAM", "teams/standard_balance.txt"),
        server=server,
        policy=f"ppo:{args.model}" if args.model else "calculator-baseline",
    )
    wins = sum(bool(battle.won) for battle in player.battles.values())
    print(f"Finished battles: {player.n_finished_battles}; wins: {wins}")
