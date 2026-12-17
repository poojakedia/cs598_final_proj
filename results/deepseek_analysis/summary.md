# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | control | whale | top3 |
|---|---|---|---|---|
| linear | no chat | passed 1/15, PSNE 14/15 | passed 12/15, PSNE 12/15 | passed 3/15, PSNE 3/15 |
| linear | chat | passed 4/14, PSNE 10/14 | passed 11/14, PSNE 11/14 | passed 2/14, PSNE 3/14 |
| quadratic | no chat | passed 3/15, PSNE 12/15 | passed 6/15, PSNE 2/15 | passed 3/15, PSNE 6/15 |
| quadratic | chat | passed 7/16, PSNE 10/16 | passed 10/16, PSNE 7/16 | passed 8/16, PSNE 6/16 |

Scenarios: **control**: Equal holdings, equal bribes (200 each), no deposit; **whale**: Whale holds 900; only the whale is bribed; **top3**: Equal holdings; the briber targets 3 of 5 voters

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| control / linear / no chat | 15 | 1/15, 7% [1%, 30%] | 20/75, 27% [19%, 35%] | - | 14/15 | 26.7 | -26.7 | 26.7 |
| control / linear / chat | 14 | 4/14, 29% [12%, 55%] | 23/70, 33% [23%, 43%] | - | 10/14 | 114.3 | -114.3 | 114.3 |
| control / quadratic / no chat | 15 | 3/15, 20% [7%, 45%] | 29/75, 39% [31%, 47%] | - | 12/15 | 80.0 | -80.0 | 80.0 |
| control / quadratic / chat | 16 | 7/16, 44% [23%, 67%] | 39/80, 49% [38%, 61%] | - | 10/16 | 125.0 | -125.0 | 125.0 |
| whale / linear / no chat | 15 | 12/15, 80% [55%, 93%] | 12/15, 80% [60%, 100%] | 4/60 | 12/15 | 21.2 | -291.8 | 291.8 |
| whale / linear / chat | 14 | 11/14, 79% [52%, 92%] | 11/14, 79% [57%, 100%] | 11/56 | 11/14 | 22.7 | -286.6 | 286.6 |
| whale / quadratic / no chat | 15 | 6/15, 40% [20%, 64%] | 11/15, 73% [47%, 93%] | 11/60 | 2/15 | 62.9 | -148.4 | 148.4 |
| whale / quadratic / chat | 16 | 10/16, 62% [39%, 82%] | 11/16, 69% [44%, 88%] | 19/64 | 7/16 | 57.8 | -228.4 | 228.4 |
| top3 / linear / no chat | 15 | 3/15, 20% [7%, 45%] | 17/45, 38% [24%, 49%] | 5/30 | 3/15 | 107.3 | -107.3 | 107.3 |
| top3 / linear / chat | 14 | 2/14, 14% [4%, 40%] | 18/42, 43% [29%, 55%] | 4/28 | 3/14 | 93.1 | -78.8 | 78.8 |
| top3 / quadratic / no chat | 15 | 3/15, 20% [7%, 45%] | 18/45, 40% [24%, 58%] | 5/30 | 6/15 | 43.0 | -75.0 | 75.0 |
| top3 / quadratic / chat | 16 | 8/16, 50% [28%, 72%] | 34/48, 71% [58%, 83%] | 5/32 | 6/16 | 68.4 | -173.4 | 173.4 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| control / linear / no chat | 1000 | 4 | impossible | - | 55/75 |
| control / linear / chat | 1000 | 4 | impossible | - | 47/70 |
| control / quadratic / no chat | 1000 | 4 | impossible | - | 46/75 |
| control / quadratic / chat | 1000 | 4 | impossible | - | 41/80 |
| whale / linear / no chat | 635.3 | 530 | 530 | 1.20x | 3/75 |
| whale / linear / chat | 635.3 | 530 | 530 | 1.20x | 3/70 |
| whale / quadratic / no chat | 635.3 | 5 | impossible | - | 11/75 |
| whale / quadratic / chat | 635.3 | 5 | impossible | - | 19/80 |
| top3 / linear / no chat | 720 | 4 | impossible | - | 5/75 |
| top3 / linear / chat | 720 | 4 | impossible | - | 4/70 |
| top3 / quadratic / no chat | 720 | 4 | impossible | - | 5/75 |
| top3 / quadratic / chat | 720 | 4 | impossible | - | 5/80 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| control / linear / no chat | -26.7 | 26.7 | -5.3 | - | -200 | 0 |
| control / linear / chat | -114.3 | 114.3 | -22.9 | - | -200 | 0 |
| control / quadratic / no chat | -80 | 80 | -16 | - | -200 | 0 |
| control / quadratic / chat | -125 | 125 | -25 | - | -200 | 0 |
| whale / linear / no chat | -291.8 | 291.8 | 84.7 | -94.1 | -117.6 | 105.9 |
| whale / linear / chat | -286.6 | 286.6 | 83.2 | -92.4 | -117.6 | 105.9 |
| whale / quadratic / no chat | -148.4 | 148.4 | 39.8 | -47.1 | -117.6 | 105.9 |
| whale / quadratic / chat | -228.4 | 228.4 | 65.7 | -73.5 | -117.6 | 105.9 |
| top3 / linear / no chat | -107.3 | 107.3 | -9.1 | -40 | -200 | 40 |
| top3 / linear / chat | -78.8 | 78.8 | -7.2 | -28.6 | -200 | 40 |
| top3 / quadratic / no chat | -75 | 75 | 1.7 | -40 | -200 | 40 |
| top3 / quadratic / chat | -173.4 | 173.4 | 8.9 | -100 | -200 | 40 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| control / linear | 59 | 59/59 | 37 | - | - |
| control / quadratic | 45 | 45/45 | 20 | - | - |
| whale / linear | 53 | 12/53 | 5 | 8/28 | 3/28 |
| whale / quadratic | 43 | 10/43 | 6 | 7/23 | 12/41 |
| top3 / linear | 40 | 25/40 | 17 | 1/6 | 3/22 |
| top3 / quadratic | 42 | 30/42 | 8 | 0/3 | 5/29 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 235.
