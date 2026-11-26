class VoterAgenr:
    def __init__(self, holdings, behavior):
        self.holdings=holdings
        self.behavior = behavior
    
    def reasoning(self, bribe_offer, bribe_deposit, proposal):
        prompt = f"""

        You are a voter in a weighted voting game.

        Your holdings: {self.holdings}

        Your bribe offer: {bribe_offer}
        
        To accept bribe offer, you must pay a deposit and if the proposal fails you will not recieve this deposit back: {bribe_deposit}
        
        Proposal value: {proposal}

        Your objective is to maximize your own payoff.

        Decide whether to vote yes or no.

        Return JSON:

        {{"accept_bribe": 0 or 1},
        {"vote": 0 or 1}}

        """

        return ask_agent(prompt)
            