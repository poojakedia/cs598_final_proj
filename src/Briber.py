BRIBER_MODES = ("simple", "aggressive", "targeted")

class BriberAgent:
    def __init__(self, mode="simple", budget=None):
        if mode not in BRIBER_MODES:
            raise ValueError(f"Unknown briber mode '{mode}'. Choose one of: {', '.join(BRIBER_MODES)}")
        self.mode=mode
        self.budget =budget
        self.holdings = 0
    def generate_offers(self,holdings, proposal):
        V = sum(holdings)
        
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
        if self.budget is not None:
            total_offer = sum(offers)
            if total_offer > self.budget:
                offers = [o * self.budget / total_offer for o in offers]
        
        return offers
    
    #if bribe offer is 0 for an agent they should not have a deposit
    def generate_deposit(self, holdings, bribe_offers, setting = True):
        if setting:
            V = sum(holdings)
            
            return [0.9 * (V / min(holdings)) if bribe_offers[ai] > 0 else 0 for ai in range(len(holdings)) ]
        return [0 for _ in holdings]
    