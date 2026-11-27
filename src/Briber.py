class BriberAgent:
    def __init__(self, mode="simple", budget=None):
        self.mode=mode
        self.budget =budget
    def generate_offers(self,holdings, proposal):
        V = sum(holdings)
        
        if self.mode == "simple":
            #offer all same
            return [proposal/10]*len(holdings)
        elif self.mode== "aggressive":
            return [1.25*(h/V)*proposal for h in holdings]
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
                    1.1 * holdings[i] / V * proposal
                )
                voting_power += holdings[i]
        if self.budget is not None:
            total_offer = sum(offers)
            if total_offer > self.budget:
                offers = [o * self.budget / total_offer for o in offers]
        
        return offers
    
    def generate_deposit(self, holdings, proposal):
        V = sum(holdings)
        return 0.1 * proposal * (V / max(holdings))
    