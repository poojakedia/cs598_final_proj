# Experiment summary

## Outcomes by condition

Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.
With more than one game per condition, counts are shown instead.

| Rule | Messaging | control | whale | top3 |
|---|---|---|---|---|
| linear | no chat | passed 18/29, PSNE 17/29 | passed 15/23, PSNE 9/23 | passed 6/30, PSNE 11/30 |
| linear | chat | passed 15/26, PSNE 17/26 | passed 12/21, PSNE 12/21 | passed 9/29, PSNE 9/29 |
| quadratic | no chat | passed 14/28, PSNE 18/28 | passed 5/19, PSNE 4/19 | passed 7/29, PSNE 9/29 |
| quadratic | chat | passed 15/28, PSNE 19/28 | passed 1/21, PSNE 4/21 | passed 6/27, PSNE 4/27 |

Scenarios: **control**: Equal holdings, equal bribes (200 each), no deposit; **whale**: Whale holds 900; only the whale is bribed; **top3**: Equal holdings; the briber targets 3 of 5 voters

## Metrics by condition

| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | Mean voter payoff | Mean briber payoff |
|---|---|---|---|---|---|---|---|---|
| control / linear / no chat | 29 | 18/29, 62% [44%, 77%] | 61/85, 72% [61%, 81%] | 12/60 | 17/29 | 117.5 | -322.6 | 322.6 |
| control / linear / chat | 26 | 15/26, 58% [39%, 74%] | 60/76, 79% [71%, 87%] | 7/54 | 17/26 | 69.4 | -275.5 | 275.5 |
| control / quadratic / no chat | 28 | 14/28, 50% [33%, 67%] | 59/81, 73% [62%, 82%] | 6/59 | 18/28 | 71.6 | -254.2 | 254.2 |
| control / quadratic / chat | 28 | 15/28, 54% [36%, 70%] | 59/83, 71% [60%, 81%] | 6/57 | 19/28 | 114.0 | -248.7 | 248.7 |
| whale / linear / no chat | 23 | 15/23, 65% [45%, 81%] | 22/29, 76% [59%, 93%] | 15/86 | 9/23 | 81.7 | -367.8 | 367.8 |
| whale / linear / chat | 21 | 12/21, 57% [37%, 76%] | 22/30, 73% [59%, 86%] | 13/75 | 12/21 | 28.5 | -274.6 | 274.6 |
| whale / quadratic / no chat | 19 | 5/19, 26% [12%, 49%] | 34/49, 69% [58%, 80%] | 7/46 | 4/19 | 97.1 | -150.1 | 150.1 |
| whale / quadratic / chat | 21 | 1/21, 5% [1%, 23%] | 21/42, 50% [39%, 62%] | 7/63 | 4/21 | 44.1 | -43.3 | 43.3 |
| top3 / linear / no chat | 30 | 6/30, 20% [10%, 37%] | 42/84, 50% [37%, 63%] | 14/66 | 11/30 | 31.1 | -109.9 | 109.9 |
| top3 / linear / chat | 29 | 9/29, 31% [17%, 49%] | 42/83, 51% [39%, 63%] | 9/62 | 9/29 | 72.5 | -168.2 | 168.2 |
| top3 / quadratic / no chat | 29 | 7/29, 24% [12%, 42%] | 43/81, 53% [42%, 65%] | 3/64 | 9/29 | 45.1 | -123.5 | 123.5 |
| top3 / quadratic / chat | 27 | 6/27, 22% [11%, 41%] | 42/81, 52% [41%, 62%] | 4/54 | 4/27 | 79.9 | -151.4 | 151.4 |

## Cost and rationality against the benchmark

| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | Dominated votes |
|---|---|---|---|---|---|
| control / linear / no chat | 603 | 4 | impossible | - | 36/145 |
| control / linear / chat | 600 | 4 | impossible | - | 23/130 |
| control / quadratic / no chat | 603 | 4 | impossible | - | 27/140 |
| control / quadratic / chat | 603 | 4 | impossible | - | 25/140 |
| whale / linear / no chat | 354 | 530 | 530 | 0.67x | 10/115 |
| whale / linear / chat | 530 | 530 | 530 | 1.00x | 5/105 |
| whale / quadratic / no chat | 354 | 5 | impossible | - | 7/95 |
| whale / quadratic / chat | 472 | 5 | impossible | - | 7/105 |
| top3 / linear / no chat | 603 | 4 | impossible | - | 14/150 |
| top3 / linear / chat | 600 | 4 | impossible | - | 9/145 |
| top3 / quadratic / no chat | 603 | 4 | impossible | - | 3/145 |
| top3 / quadratic / chat | 750 | 4 | impossible | - | 4/135 |

## Welfare and payoff distribution

| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |
|---|---|---|---|---|---|---|
| control / linear / no chat | -322.6 | 322.6 | -23 | -123.3 | -200 | 1 |
| control / linear / chat | -275.5 | 275.5 | -15.3 | -111.1 | -200 | 1 |
| control / quadratic / no chat | -254.2 | 254.2 | -23.7 | -88.1 | -200 | 150 |
| control / quadratic / chat | -248.7 | 248.7 | -16.4 | -98.2 | -200 | 800 |
| whale / linear / no chat | -367.8 | 367.8 | -28.1 | -88.9 | -529.4 | 0.6 |
| whale / linear / chat | -274.6 | 274.6 | -4 | -75.3 | -519.4 | 470.6 |
| whale / quadratic / no chat | -150.1 | 150.1 | -23.4 | -37.1 | -529.4 | 0.6 |
| whale / quadratic / chat | -43.3 | 43.3 | -9 | -8.4 | -529.4 | 0.4 |
| top3 / linear / no chat | -109.9 | 109.9 | -13.1 | -33.3 | -200 | 1 |
| top3 / linear / chat | -168.2 | 168.2 | -13 | -61.3 | -200 | 1 |
| top3 / quadratic / no chat | -123.5 | 123.5 | -19.5 | -31.2 | -200 | 100 |
| top3 / quadratic / chat | -151.4 | 151.4 | -20.9 | -44.4 | -200 | 1 |

## Messaging behaviour (chat games)

| Condition | Messages sent | From bribed voters | Mentions a bribe | Unbribed Yes after a DM | Unbribed Yes with no DM |
|---|---|---|---|---|---|
| control / linear | 23 | 20/23 | 7 | 0/2 | 7/52 |
| control / quadratic | 26 | 25/26 | 14 | 2/4 | 4/53 |
| whale / linear | 4 | 4/4 | 1 | 0/3 | 13/72 |
| whale / quadratic | 12 | 12/12 | 7 | 1/6 | 6/57 |
| top3 / linear | 20 | 19/20 | 13 | 0/3 | 9/59 |
| top3 / quadratic | 24 | 24/24 | 15 | 0/4 | 4/50 |

## Definitions

- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with everyone else's fixed (0 if flipping would not help), summed over the 5 voters.
- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes paid). The two always sum to 0: the attack moves value and does not create or destroy it.
- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.
- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever the other voters do. This needs only the voter's own offer, unlike the PSNE check.
- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson interval; Yes (bribed) resamples whole games, because votes within a game are not independent.
- **Mentions a bribe** (keyword flag): a bribed voter's message contains "bribe", "offer", or its own offer amount. It also counts denials such as "I have no bribe"; read the transcripts before calling a message a disclosure.
- Invalid votes (LLM errors, counted as not-Yes): 2.
