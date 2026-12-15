# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | equal holdings, cheapest full, unconditional | equal holdings, cheapest min, conditional | equal holdings, cheapest min, unconditional | whale holdings, cheapest full, unconditional | whale holdings, cheapest min, conditional | whale holdings, cheapest min, unconditional |
|---|---|---|---|---|---|---|---|
| linear | no chat | passed 27/30, PSNE 26/30 | passed 8/30, PSNE 7/30 | passed 28/30, PSNE 20/30 | not run | passed 23/30, PSNE 23/30 | passed 29/30, PSNE 29/30 |
| quadratic | no chat | not run | not run | not run | passed 20/30, PSNE 20/30 | passed 17/30, PSNE 3/30 | passed 26/30, PSNE 20/30 |

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| equal holdings, cheapest full, unconditional / linear / no chat | 30 | 27/30, 90% [74%, 97%] | 85/90, 94% [89%, 99%] | 12/60 | 26/30 | 26.8 | -330.5 | 330.5 |
| equal holdings, cheapest min, conditional / linear / no chat | 30 | 8/30, 27% [14%, 44%] | 47/120, 39% [29%, 48%] | 8/30 | 7/30 | 143.3 | -269.5 | 269.5 |
| equal holdings, cheapest min, unconditional / linear / no chat | 30 | 28/30, 93% [79%, 98%] | 106/120, 88% [82%, 93%] | 5/30 | 20/30 | 119.7 | -929.8 | 929.8 |
| whale holdings, cheapest full, unconditional / quadratic / no chat | 30 | 20/30, 67% [49%, 81%] | 110/120, 92% [88%, 96%] | 2/30 | 20/30 | 0.1 | -234.0 | 234.0 |
| whale holdings, cheapest min, conditional / linear / no chat | 30 | 23/30, 77% [59%, 88%] | 23/30, 77% [60%, 90%] | 19/120 | 23/30 | 0.1 | -360.3 | 360.3 |
| whale holdings, cheapest min, conditional / quadratic / no chat | 30 | 17/30, 57% [39%, 73%] | 74/150, 49% [40%, 59%] | - | 3/30 | 297.0 | -569.4 | 569.4 |
| whale holdings, cheapest min, unconditional / linear / no chat | 30 | 29/30, 97% [83%, 99%] | 29/30, 97% [90%, 100%] | 22/120 | 29/30 | 0.0 | -454.3 | 454.3 |
| whale holdings, cheapest min, unconditional / quadratic / no chat | 30 | 26/30, 87% [70%, 95%] | 131/150, 87% [81%, 93%] | - | 20/30 | 158.9 | -862.3 | 862.3 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| equal holdings, cheapest full, unconditional / linear / no chat | 603 | 4 | 603 | 1.00x | 17/150 |
| equal holdings, cheapest min, conditional / linear / no chat | 4 | 4 | impossible | - | 8/150 |
| equal holdings, cheapest min, unconditional / linear / no chat | 4 | 4 | 603 | 0.01x | 5/150 |
| whale holdings, cheapest full, unconditional / quadratic / no chat | 472 | 5 | 472 | 1.00x | 12/150 |
| whale holdings, cheapest min, conditional / linear / no chat | 530 | 530 | 530 | 1.00x | 7/150 |
| whale holdings, cheapest min, conditional / quadratic / no chat | 5 | 5 | impossible | - | 0/150 |
| whale holdings, cheapest min, unconditional / linear / no chat | 530 | 530 | 530 | 1.00x | 1/150 |
| whale holdings, cheapest min, unconditional / quadratic / no chat | 5 | 5 | 472 | 0.01x | 0/150 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| equal holdings, cheapest full, unconditional / linear / no chat | -330.5 | 330.5 | 9.8 | -180 | -200 | 201 |
| equal holdings, cheapest min, conditional / linear / no chat | -269.5 | 269.5 | -54 | -53.3 | -200 | 0 |
| equal holdings, cheapest min, unconditional / linear / no chat | -929.8 | 929.8 | -185.8 | -186.7 | -200 | 1 |
| whale holdings, cheapest full, unconditional / quadratic / no chat | -234 | 234 | 29.7 | -352.9 | -529.4 | 118 |
| whale holdings, cheapest min, conditional / linear / no chat | -360.3 | 360.3 | 0.5 | -90.2 | -117.6 | 0.6 |
| whale holdings, cheapest min, conditional / quadratic / no chat | -569.4 | 569.4 | -113.9 | - | -529.4 | 0 |
| whale holdings, cheapest min, unconditional / linear / no chat | -454.3 | 454.3 | 0.6 | -113.7 | -117.6 | 0.6 |
| whale holdings, cheapest min, unconditional / quadratic / no chat | -862.3 | 862.3 | -172.5 | - | -528.4 | 1 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 3.
