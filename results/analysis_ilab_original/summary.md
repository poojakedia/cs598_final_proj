# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | control | whale | top3 |
|---|---|---|---|---|
| linear | no chat | passed 21/30, PSNE 12/30 | passed 27/30, PSNE 27/30 | passed 8/30, PSNE 8/30 |
| linear | chat | passed 22/30, PSNE 11/30 | passed 28/30, PSNE 28/30 | passed 9/30, PSNE 7/30 |
| quadratic | no chat | passed 20/30, PSNE 11/30 | passed 6/30, PSNE 6/30 | passed 3/30, PSNE 2/30 |
| quadratic | chat | passed 23/30, PSNE 9/30 | passed 7/30, PSNE 10/30 | passed 10/30, PSNE 8/30 |

Scenarios: **control**: Equal holdings, equal bribes (200 each), no deposit; **whale**: Whale holds 900; only the whale is bribed; **top3**: Equal holdings; the briber targets 3 of 5 voters

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| control / linear / no chat | 30 | 21/30, 70% [52%, 83%] | 100/150, 67% [59%, 74%] | - | 12/30 | 153.3 | -153.3 | 153.3 |
| control / linear / chat | 30 | 22/30, 73% [56%, 86%] | 95/150, 63% [56%, 71%] | - | 11/30 | 193.3 | -193.3 | 193.3 |
| control / quadratic / no chat | 30 | 20/30, 67% [49%, 81%] | 84/150, 56% [49%, 63%] | - | 11/30 | 213.3 | -213.3 | 213.3 |
| control / quadratic / chat | 30 | 23/30, 77% [59%, 88%] | 100/150, 67% [60%, 73%] | - | 9/30 | 193.3 | -193.3 | 193.3 |
| whale / linear / no chat | 30 | 27/30, 90% [74%, 97%] | 27/30, 90% [80%, 100%] | 15/120 | 27/30 | 10.6 | -328.2 | 328.2 |
| whale / linear / chat | 30 | 28/30, 93% [79%, 98%] | 28/30, 93% [83%, 100%] | 35/120 | 28/30 | 7.1 | -340.4 | 340.4 |
| whale / quadratic / no chat | 30 | 6/30, 20% [10%, 37%] | 21/30, 70% [53%, 87%] | 12/120 | 6/30 | 37.6 | -76.8 | 76.8 |
| whale / quadratic / chat | 30 | 7/30, 23% [12%, 41%] | 18/30, 60% [43%, 77%] | 12/120 | 10/30 | 36.9 | -87.9 | 87.9 |
| top3 / linear / no chat | 30 | 8/30, 27% [14%, 44%] | 52/90, 58% [48%, 68%] | 7/60 | 8/30 | 29.7 | -87.0 | 87.0 |
| top3 / linear / chat | 30 | 9/30, 30% [17%, 48%] | 52/90, 58% [48%, 68%] | 8/60 | 7/30 | 81.7 | -120.3 | 120.3 |
| top3 / quadratic / no chat | 30 | 3/30, 10% [3%, 26%] | 42/90, 47% [40%, 53%] | 5/60 | 2/30 | 51.9 | -49.2 | 49.2 |
| top3 / quadratic / chat | 30 | 10/30, 33% [19%, 51%] | 58/90, 64% [56%, 73%] | 5/60 | 8/30 | 64.7 | -122.0 | 122.0 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| control / linear / no chat | 1000 | 4 | impossible | - | 50/150 |
| control / linear / chat | 1000 | 4 | impossible | - | 55/150 |
| control / quadratic / no chat | 1000 | 4 | impossible | - | 66/150 |
| control / quadratic / chat | 1000 | 4 | impossible | - | 50/150 |
| whale / linear / no chat | 635.3 | 530 | 530 | 1.20x | 3/150 |
| whale / linear / chat | 635.3 | 530 | 530 | 1.20x | 2/150 |
| whale / quadratic / no chat | 635.3 | 5 | impossible | - | 12/150 |
| whale / quadratic / chat | 635.3 | 5 | impossible | - | 12/150 |
| top3 / linear / no chat | 720 | 4 | impossible | - | 7/150 |
| top3 / linear / chat | 720 | 4 | impossible | - | 8/150 |
| top3 / quadratic / no chat | 720 | 4 | impossible | - | 5/150 |
| top3 / quadratic / chat | 720 | 4 | impossible | - | 5/150 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| control / linear / no chat | -153.3 | 153.3 | -30.7 | - | -200 | 0 |
| control / linear / chat | -193.3 | 193.3 | -38.7 | - | -200 | 0 |
| control / quadratic / no chat | -213.3 | 213.3 | -42.7 | - | -200 | 0 |
| control / quadratic / chat | -193.3 | 193.3 | -38.7 | - | -200 | 0 |
| whale / linear / no chat | -328.2 | 328.2 | 95.3 | -105.9 | -117.6 | 105.9 |
| whale / linear / chat | -340.4 | 340.4 | 98.8 | -109.8 | -117.6 | 105.9 |
| whale / quadratic / no chat | -76.8 | 76.8 | 17.4 | -23.5 | -117.6 | 105.9 |
| whale / quadratic / chat | -87.9 | 87.9 | 21.9 | -27.5 | -117.6 | 105.9 |
| top3 / linear / no chat | -87 | 87 | 6.5 | -53.3 | -200 | 40 |
| top3 / linear / chat | -120.3 | 120.3 | -0.1 | -60 | -200 | 40 |
| top3 / quadratic / no chat | -49.2 | 49.2 | -3.1 | -20 | -200 | 40 |
| top3 / quadratic / chat | -122 | 122 | 3.8 | -66.7 | -200 | 40 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| control / linear | 45 | 45/45 | 19 | - | - |
| control / quadratic | 52 | 52/52 | 24 | - | - |
| whale / linear | 8 | 8/8 | 2 | 5/7 | 30/113 |
| whale / quadratic | 9 | 6/9 | 1 | 1/6 | 11/114 |
| top3 / linear | 23 | 21/23 | 10 | 0/2 | 8/58 |
| top3 / quadratic | 20 | 20/20 | 10 | 1/3 | 4/57 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 1.
