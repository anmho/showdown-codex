# First Gen 9 OU sandbox match

On December 9, 2026 (Pacific), the calculator heuristic lost its first local
evaluation to poke-env's SimpleHeuristicsPlayer in 22 turns. Both sides used
the bundled Double Ghost Spikestack team by ABR. A single game cannot
estimate the heuristic's win probability.

[Server outcome](sandbox-baseline.jsonl) · [Team](../teams/standard_balance.txt)

To repeat the matchup, start the local server as described in the lab README.
The recorded simulator revision was 339b2a5245d3bf6948c7e77b28f0c2529002c8c2
and poke-env was 0.17.0. From gen9ou-lab, run

```sh
uv run --locked showdown-agent baseline --team teams/standard_balance.txt --battles 1
```

The run used the simulator's default randomness.

## Official evaluation status

The Challenge registration and authentication endpoints returned HTTP 530
(Cloudflare 1033). Its battle WebSocket returned HTTP 530. Official games
completed: 0.
