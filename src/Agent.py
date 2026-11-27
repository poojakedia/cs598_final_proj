from src.Connect import ask_agent

class VoterAgent:
    def __init__(self, holdings,agent_id):
        self.agent_id = agent_id
        self.holdings=holdings
        
    
    def reasoning(self, game):
        total_tokens = sum(game.holdings)
        loss = (self.holdings/total_tokens) * game.proposal
        bribe_offer = game.bribe_offers[self.agent_id]
        
        prompt = f"""

        You are a voter in a weighted voting game.

        Your holdings: {self.holdings}

        Your bribe offer: {bribe_offer}
        
        To accept bribe offer, you must pay a deposit and if the proposal fails you will not recieve this deposit back: {game.bribe_deposit}
        
        Proposal value: {game.proposal}

        Your objective is to maximize your own payoff.
        If proposal passes and you voted yes you will receive {bribe_offer-loss}
        else just {-1*loss}.
        If proposal fails and you voted yes you will lose your deposit {game.bribe_deposit}
        else you will have 0 payoff.

        Decide whether to vote yes or no as 1 or 0.

        Return JSON:{
        {"vote": 0 or 1,
        "reason": "brief explanation"}}

        """

        result = ask_agent(prompt)
        
        vote = str(result.get("vote"))
        reason = str(result.get("reason"))
        return {
            "agent": self.agent_id+1,
            "vote": vote,
            "reason": reason
        }
            