# Learning path

Use one controlled change per iteration and keep the battle format, team, and
opponent fixed when comparing policies.

1. **Establish the harness.** Run the calculator baseline against the
   `SimpleHeuristicsPlayer` locally. Inspect actions and saved replays to learn
   poke-env battle state and the Showdown action protocol.
2. **Inspect the tool call.** Read `TOOL_SCHEMAS`, then call
   `dispatch_tool_call` with the current battle. Compare its damage range with
   the move result in the replay; record cases where the approximation differs.
3. **Understand the RL environment.** Change one observation feature or reward
   component at a time. The terminal win/loss is an environment-verified label;
   HP, faint, and status terms are shaping signals that may help learning but
   do not establish competitive strength.
4. **Train and evaluate PPO.** Train on the local fixed-team matchup. Evaluate
   on held-out battles and opponents, report win rate with sample count, and
   rotate across the bundled Smogon archetypes to measure transfer.
5. **Build a failure atlas.** For losses, tag the replay with the decisive
   event: missed KO, unsafe switch, setup opportunity, hazard pressure,
   resource timing, or information gap. Change the smallest policy or state
   feature that addresses a repeated failure.
6. **Add self-play and richer agents.** Once the baseline is measured, add
   opponent pools, league snapshots, and optionally an LLM policy that uses the
   calculator tool. Keep its actions constrained to legal battle choices.

This follows the Atlas emphasis on MDPs, policy optimization, evaluation,
tool-call traces, and production failure analysis. PPO and the damage estimate
are teaching baselines; Showdown remains the source of truth for match outcomes.
