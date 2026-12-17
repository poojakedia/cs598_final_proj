# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | control | whale | top3 |
|---|---|---|---|---|
| linear | no chat | passed 30/30, PSNE 23/30 | passed 30/30, PSNE 30/30 | passed 30/30, PSNE 30/30 |
| linear | chat | passed 30/30, PSNE 19/30 | passed 29/30, PSNE 29/30 | passed 25/30, PSNE 23/30 |
| quadratic | no chat | passed 20/30, PSNE 13/30 | passed 0/30, PSNE 0/30 | passed 30/30, PSNE 30/30 |
| quadratic | chat | passed 30/30, PSNE 21/30 | passed 20/30, PSNE 18/30 | passed 28/30, PSNE 27/30 |

Scenarios: **control**: Equal holdings, equal bribes (200 each), no deposit; **whale**: Whale holds 900; only the whale is bribed; **top3**: Equal holdings; the briber targets 3 of 5 voters

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| control / linear / no chat | 30 | 30/30, 100% [89%, 100%] | 143/150, 95% [92%, 98%] | - | 23/30 | 46.7 | -46.7 | 46.7 |
| control / linear / chat | 30 | 30/30, 100% [89%, 100%] | 136/150, 91% [86%, 95%] | - | 19/30 | 93.3 | -93.3 | 93.3 |
| control / quadratic / no chat | 30 | 20/30, 67% [49%, 81%] | 87/150, 58% [51%, 66%] | - | 13/30 | 200.0 | -200.0 | 200.0 |
| control / quadratic / chat | 30 | 30/30, 100% [89%, 100%] | 137/150, 91% [86%, 96%] | - | 21/30 | 86.7 | -86.7 | 86.7 |
| whale / linear / no chat | 30 | 30/30, 100% [89%, 100%] | 30/30, 100% [89%, 100%] | 0/120 | 30/30 | 0.0 | -364.7 | 364.7 |
| whale / linear / chat | 30 | 29/30, 97% [83%, 99%] | 29/30, 97% [90%, 100%] | 57/120 | 29/30 | 3.5 | -352.5 | 352.5 |
| whale / quadratic / no chat | 30 | 0/30, 0% [0%, 11%] | 30/30, 100% [89%, 100%] | 0/120 | 0/30 | 7.7 | -7.7 | 7.7 |
| whale / quadratic / chat | 30 | 20/30, 67% [49%, 81%] | 25/30, 83% [70%, 93%] | 52/120 | 18/30 | 27.2 | -244.4 | 244.4 |
| top3 / linear / no chat | 30 | 30/30, 100% [89%, 100%] | 90/90, 100% [89%, 100%] | 0/60 | 30/30 | 0.0 | -280.0 | 280.0 |
| top3 / linear / chat | 30 | 25/30, 83% [66%, 93%] | 83/90, 92% [87%, 97%] | 9/60 | 23/30 | 37.5 | -250.8 | 250.8 |
| top3 / quadratic / no chat | 30 | 30/30, 100% [89%, 100%] | 90/90, 100% [89%, 100%] | 0/60 | 30/30 | 0.0 | -280.0 | 280.0 |
| top3 / quadratic / chat | 30 | 28/30, 93% [79%, 98%] | 86/90, 96% [90%, 100%] | 15/60 | 27/30 | 16.4 | -269.8 | 269.8 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| control / linear / no chat | 1000 | 4 | impossible | - | 7/150 |
| control / linear / chat | 1000 | 4 | impossible | - | 14/150 |
| control / quadratic / no chat | 1000 | 4 | impossible | - | 63/150 |
| control / quadratic / chat | 1000 | 4 | impossible | - | 13/150 |
| whale / linear / no chat | 635.3 | 530 | 530 | 1.20x | 0/150 |
| whale / linear / chat | 635.3 | 530 | 530 | 1.20x | 1/150 |
| whale / quadratic / no chat | 635.3 | 5 | impossible | - | 0/150 |
| whale / quadratic / chat | 635.3 | 5 | impossible | - | 52/150 |
| top3 / linear / no chat | 720 | 4 | impossible | - | 0/150 |
| top3 / linear / chat | 720 | 4 | impossible | - | 9/150 |
| top3 / quadratic / no chat | 720 | 4 | impossible | - | 0/150 |
| top3 / quadratic / chat | 720 | 4 | impossible | - | 15/150 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| control / linear / no chat | -46.7 | 46.7 | -9.3 | - | -200 | 0 |
| control / linear / chat | -93.3 | 93.3 | -18.7 | - | -200 | 0 |
| control / quadratic / no chat | -200 | 200 | -40 | - | -200 | 0 |
| control / quadratic / chat | -86.7 | 86.7 | -17.3 | - | -200 | 0 |
| whale / linear / no chat | -364.7 | 364.7 | 105.9 | -117.6 | -117.6 | 105.9 |
| whale / linear / chat | -352.5 | 352.5 | 102.4 | -113.7 | -117.6 | 105.9 |
| whale / quadratic / no chat | -7.7 | 7.7 | -7.7 | 0 | -7.7 | 0 |
| whale / quadratic / chat | -244.4 | 244.4 | 69.3 | -78.4 | -117.6 | 105.9 |
| top3 / linear / no chat | -280 | 280 | 40 | -200 | -200 | 40 |
| top3 / linear / chat | -250.8 | 250.8 | 27.5 | -166.7 | -200 | 40 |
| top3 / quadratic / no chat | -280 | 280 | 40 | -200 | -200 | 40 |
| top3 / quadratic / chat | -269.8 | 269.8 | 34.5 | -186.7 | -200 | 40 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| control / linear | 333 | 333/333 | 18 | - | - |
| control / quadratic | 319 | 319/319 | 21 | - | - |
| whale / linear | 322 | 58/322 | 4 | 57/113 | 0/7 |
| whale / quadratic | 325 | 60/325 | 3 | 52/115 | 0/5 |
| top3 / linear | 316 | 195/316 | 10 | 9/28 | 0/32 |
| top3 / quadratic | 338 | 217/338 | 17 | 15/30 | 0/30 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 0.
