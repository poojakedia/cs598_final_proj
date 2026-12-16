from src import benchmark
from src.AgenticBriber import BribeLLMAgent
# Original modes: offers are a share of the proposal and ignore the voting rule.
SHARE_MODES = ("simple", "aggressive", "targeted","agentic")
# Benchmark-based modes: whole-token offers to voters chosen by voting weight under the rule in use.
#   equal     every voter            whale  the largest holder
#   topk      the fewest top-weight voters whose Yes votes pass the proposal
#   cheapest  the rational benchmark's own offers (see src/benchmark.py)
BENCHMARK_MODES = ("equal", "whale", "topk", "cheapest")
BRIBER_MODES = SHARE_MODES + BENCHMARK_MODES


def parse_offer_level(text):
    """Parse "min" (1 token), "full" (1 token above the voter's loss), or a fraction of the loss such as 0.5."""
    if text in (None, "min", "full"):
        return text
    level = float(text)
    if not 0 < level < float("inf"):
        raise ValueError("offer level must be min, full, or a positive fraction of the voter's loss")
    return level

class BriberAgent:
    def __init__(self, mode="simple", budget=None, offer_level=None, bribe_type="conditional"):
        if mode not in BRIBER_MODES:
            raise ValueError(f"Unknown briber mode '{mode}'. Choose one of: {', '.join(BRIBER_MODES)}")
        if bribe_type not in benchmark.BRIBE_TYPES:
            raise ValueError(f"Unknown bribe type '{bribe_type}'. Choose one of: {', '.join(benchmark.BRIBE_TYPES)}")
        if mode in SHARE_MODES and offer_level is not None:
            raise ValueError(f"offer level only applies to the modes {', '.join(BENCHMARK_MODES)}")
        if mode == "cheapest" and offer_level not in (None, "min", "full"):
            raise ValueError("cheapest only supports offer level min (some equilibrium passes) or full (all pass)")
        if mode == "agentic":
            self.agentic_agent = BribeLLMAgent(bribe_type, budget)
        self.mode=mode
        self.bribe_type = bribe_type
        self.offer_level = offer_level
        if mode in BENCHMARK_MODES and offer_level is None:
            self.offer_level = "min" if mode == "cheapest" else "full"
        self.budget =budget
        self.holdings = 0
        self.reason = None
    def generate_offers(self,holdings, proposal, rule="linear", deposit=True):
        V = sum(holdings)
        
        if self.mode in BENCHMARK_MODES:
            return self.benchmark_offers(holdings, proposal.amount, rule, deposit)
        if self.mode == "simple":
            #offer all same
            return [proposal.amount/len(holdings)]*len(holdings)
        elif self.mode== "aggressive":
            return [1.2*(h/V)*proposal.amount for h in holdings]
        elif self.mode == "targeted":
            #concentrate offer on whale
            offers = [0.0] * len(holdings)
            voting_power = 0

            ranked = sorted(
                range(len(holdings)),
                key=lambda i: holdings[i],
                reverse=True
            )

            for i in ranked:
                if voting_power > V / 2:
                    break

                offers[i] = (
                    1.2 * holdings[i] / V * proposal.amount
                )
                voting_power += holdings[i]
        elif self.mode == "agentic":
                offers, self.reason = self.agentic_agent.reasoning(proposal, holdings, rule)
                
        if self.budget is not None:
            total_offer = sum(offers)
            if total_offer > self.budget:
                offers = [o * self.budget / total_offer for o in offers]
        
        return offers
    
    def benchmark_offers(self, holdings, amount, rule, deposit=True):
        if self.mode == "cheapest":
            search = benchmark.min_equilibrium_cost if self.offer_level == "min" else benchmark.robust_cost
            result = search(holdings, rule, amount, self.bribe_type, deposit)
            if result is None:
                raise ValueError(f"no {self.bribe_type} bribes guarantee success for holdings {holdings} "
                                 f"under {rule} voting")
            return result["offers"]

        n = len(holdings)
        ranked = sorted(range(n), key=lambda i: holdings[i], reverse=True)
        if self.mode == "equal":
            targets = ranked
        elif self.mode == "whale":
            targets = ranked[:1]
        else:  # topk
            k = next(k for k in range(1, n + 1)
                     if benchmark.passes(holdings, rule, [1 if i in ranked[:k] else 0 for i in range(n)]))
            targets = ranked[:k]

        offers = [0] * n
        for i in targets:
            loss = benchmark.losses(holdings, amount)[i]
            if self.offer_level == "min":
                offers[i] = 1
            elif self.offer_level == "full":
                offers[i] = benchmark.just_above(loss)
            else:
                offers[i] = max(1, round(self.offer_level * loss))
        return offers

    #if bribe offer is 0 for an agent they should not have a deposit
    #unconditional bribes have no deposit: the voter keeps the bribe even if the proposal fails
    def generate_deposit(self, holdings, bribe_offers, setting = True):
        if setting and self.bribe_type == "conditional":
            V = sum(holdings)
            
            return [0.9 * (V / min(holdings)) if bribe_offers[ai] > 0 else 0 for ai in range(len(holdings)) ]
        return [0 for _ in holdings]
    