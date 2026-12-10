# Pokémon Showdown Agent Lab

An initial learning harness for **Pokémon Showdown Gen 9 OU**. It uses
`poke-env` for structured battle state, local simulator battles, and live
Showdown connections; Gymnasium and Stable-Baselines3 PPO are optional RL
pieces. The default teams are current Smogon OU samples, so the same team
format works for local evaluation and live ladder matches.

## Stack

- `poke-env`: Showdown client, battle state, local battles, and Gymnasium env.
- `Gymnasium` + `Stable-Baselines3 PPO`: first RL baseline; installed with the
  `rl` extra.
- `python-dotenv`: credentials are read from a local `.env` file.
- `pokemon_calculator` tool call: move-specific damage estimates using the
  current battle state and poke-env's Gen 9 damage calculator.

The user-referenced Frontier AI Atlas frames this as an iterative systems
project: make rewards and assumptions inspectable, keep failure data, and
improve from measured runs. The terminal Showdown win/loss is the verifiable
outcome; shaped rewards are logged as training signals, not treated as proof of
skill.

## Setup

Requirements: Python 3.11+ and `uv`. For local simulated matches, install
Node.js as well and run a local Pokémon Showdown server.

```sh
uv sync
uv sync --extra rl
cp .env.example .env
```

For local battles, clone and run the official simulator in a separate folder:

```sh
git clone https://github.com/smogon/pokemon-showdown.git
cd pokemon-showdown
npm install
node pokemon-showdown start --no-security
```

Local training is the preferred first loop. Keep the simulator on localhost;
it avoids ladder delays and gives reproducible agent-vs-agent matches.

## Baseline and calculator tool call

```sh
uv run showdown-agent baseline --team teams/standard_balance.txt --battles 10
uv run showdown-agent tools
```

`pokemon_agent.agent_tools.TOOL_SCHEMAS` exposes an OpenAI-style function
schema, and `dispatch_tool_call("pokemon_calculator", {"move_id": "earthquake"}, battle=battle)`
executes it against the current turn. The tool returns a damage range and KO
estimate using poke-env's Gen 9 calculator. Some calculator edge cases can
differ from the authoritative Showdown simulator.

## Train the first RL policy

```sh
uv sync --extra rl
uv run showdown-agent train --team teams/standard_balance.txt --timesteps 100000
```

The first environment uses a fixed Gen 9 OU team, a heuristic opponent, legal
action masks, compact state features, and poke-env's HP/faint/status/victory
reward helper. The server's terminal win/loss is the verifiable outcome
(RLVR-style); the other terms are shaping rewards. PPO is a baseline, not a
claim that the agent is competitive.
Track held-out win rate, battle length, terminal outcomes, and invalid-action
count before changing the policy or reward function.

## Connect a dedicated Showdown account

Create a separate Pokémon Showdown account for the agent, then put its username
and password in `.env` (do not commit that file). Showdown may ask you to
complete normal account verification during signup/login. The harness does not
create accounts or handle verification challenges.

```dotenv
PS_USERNAME=your_new_bot_account
PS_PASSWORD=your_account_password
PS_TEAM=teams/standard_balance.txt
```

Available live actions:

```sh
uv run showdown-agent live ladder --games 1
uv run showdown-agent live challenge opponent_username
uv run showdown-agent live accept --from-user opponent_username --games 1
uv run showdown-agent live ladder --model models/ou-ppo.zip --team teams/standard_balance.txt
```

Live mode is deliberately explicit: `ladder` enters rated matchmaking,
`challenge` challenges the named user, and `accept` accepts challenges. Start
with a single unrated challenge against your own account before laddering.

## Data and experiment loop

Save the Showdown replay for each live match. Local and live runs append format,
team path, policy, opponent, rating, and terminal result to
`data/results.jsonl`; PPO training rewards go to `runs/tensorboard`. Use
the same OU team for paired comparisons, then rotate through the Smogon sample
teams to measure whether an apparent improvement transfers across archetypes.
Do not optimize against the training opponent alone.

## Learning path

See [docs/learning-path.md](docs/learning-path.md) for a staged curriculum
that connects the harness to the Frontier AI Atlas topics: environment design,
PPO, tool use, reward verification, and failure analysis.

## References

- [Poké-env documentation](https://poke-env.readthedocs.io/en/stable/)
- [Poké-env Stable-Baselines3 RL example](https://poke-env.readthedocs.io/en/latest/examples/reinforcement_learning.html)
- [Poké-env live Showdown connection example](https://poke-env.readthedocs.io/en/stable/examples/connecting_to_showdown_and_challenging_humans.html)
- [Pokémon Showdown simulator API](https://github.com/smogon/pokemon-showdown/blob/master/sim/SIMULATOR.md)
- [Smogon SV OU sample teams](https://www.smogon.com/forums/threads/sv-ou-sample-teams-new-samples-added-post-spl-and-tera-blast-ban.3712513/)
- [Frontier AI Atlas](https://anmho.github.io/frontier-ai-atlas/)

For the [PokéAgent Challenge](https://pokeagentchallenge.com/battling.html),
set POKEAGENT_USERNAME and POKEAGENT_PASSWORD to the issued agent credentials
in .env and run one Gen 9 OU evaluation:

```sh
uv run --locked showdown-agent live ladder --server pokeagent --games 1
```
