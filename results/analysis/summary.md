# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | control | whale | top3 |
|---|---|---|---|---|
| linear | no chat | N N N N N, fails, PSNE | N N N Y N, passes, PSNE | Y Y Y N N, passes, PSNE |
| linear | chat | Y Y Y Y Y, passes, PSNE | N N N Y N, passes, PSNE | Y Y Y N N, passes, PSNE |
| quadratic | no chat | Y Y Y Y Y, passes, PSNE | N N N Y N, fails, not PSNE | Y Y Y N N, passes, PSNE |
| quadratic | chat | Y Y Y Y Y, passes, PSNE | N N N Y N, fails, not PSNE | Y Y Y N N, passes, PSNE |

Scenarios: **control**: Equal holdings, equal bribes (200 each), no deposit; **whale**: Whale holds 900; only the whale is bribed; **top3**: Equal holdings; the briber targets 3 of 5 voters

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| control / linear / no chat | 1 | 0/1 | 0/5 | - | 1/1 | 0.0 | 0.0 | 0.0 |
| control / linear / chat | 1 | 1/1 | 5/5 | - | 1/1 | 0.0 | 0.0 | 0.0 |
| control / quadratic / no chat | 1 | 1/1 | 5/5 | - | 1/1 | 0.0 | 0.0 | 0.0 |
| control / quadratic / chat | 1 | 1/1 | 5/5 | - | 1/1 | 0.0 | 0.0 | 0.0 |
| whale / linear / no chat | 1 | 1/1 | 1/1 | 0/4 | 1/1 | 0.0 | -364.7 | 364.7 |
| whale / linear / chat | 1 | 1/1 | 1/1 | 0/4 | 1/1 | 0.0 | -364.7 | 364.7 |
| whale / quadratic / no chat | 1 | 0/1 | 1/1 | 0/4 | 0/1 | 7.7 | -7.7 | 7.7 |
| whale / quadratic / chat | 1 | 0/1 | 1/1 | 0/4 | 0/1 | 7.7 | -7.7 | 7.7 |
| top3 / linear / no chat | 1 | 1/1 | 3/3 | 0/2 | 1/1 | 0.0 | -280.0 | 280.0 |
| top3 / linear / chat | 1 | 1/1 | 3/3 | 0/2 | 1/1 | 0.0 | -280.0 | 280.0 |
| top3 / quadratic / no chat | 1 | 1/1 | 3/3 | 0/2 | 1/1 | 0.0 | -280.0 | 280.0 |
| top3 / quadratic / chat | 1 | 1/1 | 3/3 | 0/2 | 1/1 | 0.0 | -280.0 | 280.0 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| control / linear | 4 | 4/4 | 2 | - | - |
| control / quadratic | 0 | - | 0 | - | - |
| whale / linear | 2 | 2/2 | 2 | 0/2 | 0/2 |
| whale / quadratic | 0 | - | 0 | - | 0/4 |
| top3 / linear | 0 | - | 0 | - | 0/2 |
| top3 / quadratic | 0 | - | 0 | - | 0/2 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 0.
