# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | custom |
|---|---|---|
| linear | no chat | passed 16/45, PSNE 29/45 |
| linear | chat | passed 17/42, PSNE 24/42 |
| quadratic | no chat | passed 12/45, PSNE 20/45 |
| quadratic | chat | passed 25/48, PSNE 23/48 |

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| custom / linear / no chat | 45 | 16/45, 36% [23%, 50%] | 49/135, 36% [29%, 44%] | 9/90 | 29/45 | 51.7 | -141.9 | 141.9 |
| custom / linear / chat | 42 | 17/42, 40% [27%, 56%] | 52/126, 41% [33%, 50%] | 15/84 | 24/42 | 76.7 | -159.9 | 159.9 |
| custom / quadratic / no chat | 45 | 12/45, 27% [16%, 41%] | 58/135, 43% [36%, 51%] | 16/90 | 20/45 | 62.0 | -101.1 | 101.1 |
| custom / quadratic / chat | 48 | 25/48, 52% [38%, 66%] | 84/144, 58% [50%, 67%] | 24/96 | 23/48 | 83.7 | -175.6 | 175.6 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| custom / linear / no chat | 1000 | 4 | impossible | - | 63/225 |
| custom / linear / chat | 1000 | 4 | impossible | - | 54/210 |
| custom / quadratic / no chat | 1000 | 4 | impossible | - | 62/225 |
| custom / quadratic / chat | 1000 | 4 | impossible | - | 65/240 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| custom / linear / no chat | -141.9 | 141.9 | 3.4 | -76.1 | -200 | 105.9 |
| custom / linear / chat | -159.9 | 159.9 | -5.9 | -71.1 | -200 | 105.9 |
| custom / quadratic / no chat | -101.1 | 101.1 | -3.9 | -44.7 | -200 | 105.9 |
| custom / quadratic / chat | -175.6 | 175.6 | -3.6 | -82.4 | -200 | 105.9 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| custom / linear | 152 | 96/152 | 59 | 9/34 | 6/50 |
| custom / quadratic | 130 | 85/130 | 34 | 7/26 | 17/70 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 235.
