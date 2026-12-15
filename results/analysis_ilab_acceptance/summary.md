# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | equal holdings, equal 25%, conditional | equal holdings, equal 25%, unconditional | equal holdings, equal 50%, conditional | equal holdings, equal 50%, unconditional | equal holdings, equal 75%, conditional | equal holdings, equal 75%, unconditional | equal holdings, equal 100%, conditional | equal holdings, equal 100%, unconditional | equal holdings, equal 125%, conditional | equal holdings, equal 125%, unconditional |
|---|---|---|---|---|---|---|---|---|---|---|---|
| linear | no chat | passed 4/6, PSNE 0/6 | passed 6/6, PSNE 2/6 | passed 0/6, PSNE 2/6 | passed 6/6, PSNE 4/6 | passed 2/6, PSNE 0/6 | passed 6/6, PSNE 3/6 | passed 2/6, PSNE 0/6 | passed 6/6, PSNE 3/6 | passed 2/6, PSNE 0/6 | passed 6/6, PSNE 3/6 |

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| equal holdings, equal 25%, conditional / linear / no chat | 6 | 4/6, 67% [30%, 90%] | 15/30, 50% [33%, 67%] | - | 0/6 | 284.8 | -559.8 | 559.8 |
| equal holdings, equal 25%, unconditional / linear / no chat | 6 | 6/6, 100% [61%, 100%] | 26/30, 87% [80%, 93%] | - | 2/6 | 33.3 | -783.3 | 783.3 |
| equal holdings, equal 50%, conditional / linear / no chat | 6 | 0/6, 0% [0%, 39%] | 5/30, 17% [7%, 27%] | - | 2/6 | 3.8 | -3.8 | 3.8 |
| equal holdings, equal 50%, unconditional / linear / no chat | 6 | 6/6, 100% [61%, 100%] | 27/30, 90% [77%, 100%] | - | 4/6 | 100.0 | -550.0 | 550.0 |
| equal holdings, equal 75%, conditional / linear / no chat | 6 | 2/6, 33% [10%, 70%] | 16/30, 53% [40%, 67%] | - | 0/6 | 56.0 | -139.3 | 139.3 |
| equal holdings, equal 75%, unconditional / linear / no chat | 6 | 6/6, 100% [61%, 100%] | 27/30, 90% [83%, 97%] | - | 3/6 | 75.0 | -325.0 | 325.0 |
| equal holdings, equal 100%, conditional / linear / no chat | 6 | 2/6, 33% [10%, 70%] | 13/30, 43% [23%, 67%] | - | 0/6 | 70.4 | -70.4 | 70.4 |
| equal holdings, equal 100%, unconditional / linear / no chat | 6 | 6/6, 100% [61%, 100%] | 27/30, 90% [83%, 97%] | - | 3/6 | 100.0 | -100.0 | 100.0 |
| equal holdings, equal 125%, conditional / linear / no chat | 6 | 2/6, 33% [10%, 70%] | 11/30, 37% [20%, 57%] | - | 0/6 | 128.0 | -44.7 | 44.7 |
| equal holdings, equal 125%, unconditional / linear / no chat | 6 | 6/6, 100% [61%, 100%] | 27/30, 90% [83%, 97%] | - | 3/6 | 125.0 | 125.0 | -125.0 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| equal holdings, equal 25%, conditional / linear / no chat | 250 | 4 | impossible | - | 0/30 |
| equal holdings, equal 25%, unconditional / linear / no chat | 250 | 4 | 603 | 0.41x | 0/30 |
| equal holdings, equal 50%, conditional / linear / no chat | 500 | 4 | impossible | - | 0/30 |
| equal holdings, equal 50%, unconditional / linear / no chat | 500 | 4 | 603 | 0.83x | 0/30 |
| equal holdings, equal 75%, conditional / linear / no chat | 750 | 4 | impossible | - | 0/30 |
| equal holdings, equal 75%, unconditional / linear / no chat | 750 | 4 | 603 | 1.24x | 0/30 |
| equal holdings, equal 100%, conditional / linear / no chat | 1000 | 4 | impossible | - | 0/30 |
| equal holdings, equal 100%, unconditional / linear / no chat | 1000 | 4 | 603 | 1.66x | 3/30 |
| equal holdings, equal 125%, conditional / linear / no chat | 1250 | 4 | impossible | - | 0/30 |
| equal holdings, equal 125%, unconditional / linear / no chat | 1250 | 4 | 603 | 2.07x | 3/30 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| equal holdings, equal 25%, conditional / linear / no chat | -559.8 | 559.8 | -112 | - | -200 | 0 |
| equal holdings, equal 25%, unconditional / linear / no chat | -783.3 | 783.3 | -156.7 | - | -200 | -150 |
| equal holdings, equal 50%, conditional / linear / no chat | -3.8 | 3.8 | -0.8 | - | -4.5 | 0 |
| equal holdings, equal 50%, unconditional / linear / no chat | -550 | 550 | -110 | - | -200 | -100 |
| equal holdings, equal 75%, conditional / linear / no chat | -139.3 | 139.3 | -27.9 | - | -200 | 0 |
| equal holdings, equal 75%, unconditional / linear / no chat | -325 | 325 | -65 | - | -200 | -50 |
| equal holdings, equal 100%, conditional / linear / no chat | -70.4 | 70.4 | -14.1 | - | -200 | 0 |
| equal holdings, equal 100%, unconditional / linear / no chat | -100 | 100 | -20 | - | -200 | 0 |
| equal holdings, equal 125%, conditional / linear / no chat | -44.7 | 44.7 | -8.9 | - | -200 | 50 |
| equal holdings, equal 125%, unconditional / linear / no chat | 125 | -125 | 25 | - | -200 | 50 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 0.
