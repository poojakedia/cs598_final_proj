# Project Objective 

In this project, we will examine how agents behave in a DAO governance system given collusion and bribery incentives via an external briber agent. We will assess the outcomes of such DAO-based strategic games in terms of system welfare, DAO security, and agent welfare. The game has three strategic layers: a briber versus voters, voters versus each other, and the designer who chooses the voting rule.
The project applies several course topics: choosing the voting rule is a mechanism design problem, the briber and voters play a collusion game, and each rule is a social choice function whose outcome depends on how strategic agents respond to it. We ask whether LLM agents behave like the strategic agents these models we’ve studied assume them to be.


# Voting Mechanism
In our LLM agent arena, we will invoke different voting schemes. 
1. Linear Voting, where each token counts as one vote, so influence is proportional to holdings. A player can have more than one token. 
2. Quadratic Voting, where casting v votes costs v² tokens, so a member's voting authority scales in terms of the square root of their token holdings. This is vulnerable to Sybil attacks, which we can explore in future work if we implement wallets and wallet splitting. 
3. Time-locked (vote-escrow) Voting, where voters lock tokens for a period, and longer locks give more voting power, as in Curve's veCRV. Locking blocks borrow-vote-return attacks and makes voters bear the long-term consequences of their votes.

# Methodology
Each game is one vote on one proposal. The players are five LLM voter agents and one briber. Note that five agents is an arbitrary choice we made for the experimental design. The DAO holds a treasury, and the proposal transfers part of it to the briber. If the proposal passes, voters lose value in proportion to their token holdings, thus honest voters should reject it. Token holdings are user-determined in our simulator. We use specific holding distributions for experimentation as indicated in our results section.
Each game has five components: 
1. The proposal is defined with user-specified amount 
2. The briber determines private offers for yes votes (done programmatically and with an LLM Agent)
3. Agents are given their bribe offers privately and their expected payoffs depending on their vote, conditioned on the passage/failure of the proposal.
    a. We optionally allow the game to contain a messaging channel between agents (can be set via –chat flag) to allow explicit collusion between agents.
4. Voting agents cast their votes based on their expectations of their potential payoffs and provide brief reasoning for their choice.
5. Payoffs are computed and the voting outcome is revealed. If the proposal passes, it is “executed” via our DAO Treasury simulation.

The briber is first scripted programmatically, making controlled offers so we can trace each agent’s acceptance as bribe size changes, and is then replaced by an LLM briber to test strategic bribing. In a second experiment, the same agents vote on a sequence of proposals so that cartels and reputation can form.
We vary three treatments: the voting rule (token, quadratic, or time-locked), the agent’s objective (maximize its own payoff or maximize DAO welfare), and the bribe type. An unconditional bribe is paid for a yes vote regardless of the outcome; a conditional bribe is paid only if the proposal passes. The core experiment crosses voting rules with an objective on one inexpensive pretrained open-weight model family, with about 30 games per condition. A cross-model comparison (e.g., Llama, Qwen, Mistral, and one frontier model) runs only under token voting. All data is simulated in our own Python environment, which borrows design ideas from Agent Arena: prompted agent rules, state-changing modules, and contract-style rule enforcement.


# How to run

Requires a running [Ollama](https://ollama.com) server with the model pulled (`ollama pull qwen3.5:9b`) or specified model of your choice that is supported by Ollama.

```
pip install -r requirements.txt
python -m src.main
```

Run with no flags to be prompted for the proposal amount (e.g. 1000), holdings (e.g. 200 200 200 900 200),
briber behavior (simple / aggressive / targeted / equal / whale / topk / cheapest / agentic), voting rule (linear / quadratic) and whether to enable the
private DM phase. Or pass everything as flags:

```
python -m src.main --proposal 1000 --holdings 200 200 200 900 200 --briber targeted --rule quadratic --chat --rounds 3
```

| Flag | Meaning |
|---|---|
| `--rule linear\|quadratic` | voting rule |
| `--chat` / `--no-chat` | private 1-on-1 DM phase before the vote (collusion treatment) |
| `--rounds N` | DM rounds; each round every voter messages one other voter or passes (default 3) |
| `--no-deposit` | control: bribed voters pay no deposit if the proposal fails |
| `--briber MODE` | `simple`, `aggressive`, `targeted`: shares of the proposal, ignoring the voting rule. `equal`, `whale`, `topk`, `cheapest`: whole-token offers based on the rational benchmark (below) |
| `--offer-level L` | size of benchmark-based offers: `min` (1 token), `full` (1 token above the voter's loss), or a fraction of the loss such as `0.5` |
| `--bribe-type T` | `conditional` (default): paid for a Yes vote only if the proposal passes. `unconditional`: paid for any Yes vote, no deposit |
| `--seed N` | makes a game repeatable on the same hardware; only matters above temperature 0 |
| `--model`, `--temperature`, `--num-ctx` | Ollama settings (default `qwen3.5:9b`, 0.0, 4096 / 8192 with chat) |
| `--out PATH` | JSON game log (default `results/game_<timestamp>.json`) |
| `--verbose` | print prompts and raw model output |

Each game log records the config, offers, deposits, the full DM transcript (including each voter's private
reasoning), the who-messaged-whom matrix (`dm_counts`), every vote with its reason and analysis, the outcome,
all pure-strategy Nash equilibria, and whether the LLM voting profile is one of them.

Offline tests (no Ollama needed): `python -m pytest tests`

# Rational benchmark

```
python -m src.benchmark                                                      # equal holdings and the whale
python -m src.benchmark --holdings 200 200 200 900 200 --proposal 1000       # any holdings, up to 6 voters
```

This finds the cheapest whole-token bribes that pass the proposal if every voter is rational, by checking every vote
profile for every bribe vector that could matter. It reports two costs (proposal = 1000):

| Holdings, rule | Cheapest equilibrium | Guaranteed, conditional | Guaranteed, unconditional |
|---|---|---|---|
| Equal, either rule | 4 | impossible | 603 |
| Whale, linear | 530 | 530 | 530 |
| Whale, quadratic | 5 | impossible | 472 |

- **Cheapest equilibrium**: some pure-strategy Nash equilibrium passes the proposal, with every Yes voter paid.
- **Guaranteed**: every pure-strategy Nash equilibrium passes it.

Rules: the proposal passes only if the Yes weight is strictly more than half, so ties fail. Voters cannot abstain, and
an invalid vote counts as No. "Quadratic" means a voter's weight is the square root of its holdings: voters do not
choose how many votes to buy, and no tokens are spent.

# Running the experiment grid

The batch runner plays the three scenarios from the results table (control, whale, top3) under both voting
rules, with and without private messaging: 12 conditions, 1 game each by default. Each game is saved to
`results/batch/<scenario>_<rule>_<chat|nochat>_r<rep>.json`; games already on disk are skipped, so you can
stop it with Ctrl+C and rerun the same command to resume.

```
python -m experiments.run_batch --dry-run     # show the plan and a time estimate
python -m experiments.run_batch               # run everything not yet done
python -m experiments.run_batch --scenarios whale --rules quadratic --chat on   # a subset
```

Two more grids test the benchmark's own offers (`--grid benchmark`) and how acceptance changes with the size of the
bribe (`--grid acceptance`). For repeated games use a temperature above 0 and `--seed-base`, and a new `--outdir` so
they are not mixed with the temperature-0 games:

```
python -m experiments.run_batch --grid benchmark --reps 30 --temperature 0.7 --seed-base 1 --outdir results/ilab_benchmark
```

## On iLab (SLURM)

From a clone under `/common/users/$USER` on an iLab machine:

```
bash scripts/ilab_setup.sh                   # once: installs Ollama, the model and the Python packages
sbatch scripts/ilab_batch.sh --scenarios whale --rules quadratic --temperature 0.7 --seed-base 1 --outdir results/pilot
for i in 1 2 3 4; do                         # after the pilot works: 4 jobs, one GPU each
    sbatch scripts/ilab_batch.sh --grid original --reps 30 --temperature 0.7 --seed-base 1 \
        --outdir results/ilab_original --shard $i/4
done
squeue -u $USER                              # check progress; output is in slurm_dao_<job>.log
```

Submitting the same command again continues an interrupted batch.

Then summarize:

```
python -m experiments.analyze                 # reads results/batch, writes results/analysis
```

Run MODEL={open_weight_model} bash scripts/ilab_setup.sh to run cross comparisons with other models 

`results/analysis/` gets `summary.md`, `games.csv` / `summary.csv`, and two charts: `welfare_by_condition.png`
(total voter payoff, messaging vs none) and `dm_heatmaps.png` (who messaged whom).
