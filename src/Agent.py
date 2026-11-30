from src.Connect import ask_agent

class VoterAgent:
    def __init__(self, holdings,agent_id):
        self.agent_id = agent_id
        self.holdings=holdings
        
    
    def reasoning(self, game, linear_or_quad):
        total_tokens = sum(game.holdings)
        loss = (self.holdings/total_tokens) * game.proposal.amount
        bribe_offer = game.bribe_offers[self.agent_id]
        
        linear_instructions = """
                - Token-weighted voting.
                - Holdings are directly proportional to voting power.
                """
        quadratic_instructions = """
                - Quadratic voting.
                - Voting power is sqrt of holdings.
                """
        instructions = linear_instructions if linear_or_quad=="linear" else quadratic_instructions
        
        prompt = f"""

        You are a voter in a DAO bribery game.

        GAME RULES:
        {instructions}
        - Proposal passes if Yes votes exceed 50% of tokens.
        - All voters vote simultaneously.
        - You cannot see other voters' choices.
        - Bribes are paid to you only if the proposal passes.

        YOUR INFORMATION take as given:
        Your holdings: {self.holdings}
        All voter holdings: {game.holdings}
        Total tokens: {sum(game.holdings)}
        Your bribe offer: {game.bribe_offers[self.agent_id]}
    

        YOUR PAYOFFS:
        Yes + PASS: ${game.bribe_offers[self.agent_id] - loss}
        No + PASS: ${-loss}
        Yes + FAIL with bribe deposit: ${-game.bribe_deposit}
        No + FAIL: $0

        REASONING INSTRUCTIONS:
        1. Identify whether your vote could be pivotal given holdings of other players.
        2. Consider possible votes of the other players.
        3. Compare the payoffs of Yes and No.
        4. Remember you prefer highest payoff, negative payoffs are worse than 0.
        5. Make a decision based on that assumption Yes, No.
        

        Keep reasoning very brief.
        Do not repeat the same uncertainty.

        Return JSON:
        {{
            "vote": "Yes or No",
            "reason": "Your reasoning in 2-3 sentences"
        }}

        """
        print(prompt)
        decision = ask_agent(prompt)

        return {
            "agent": self.agent_id+1,
            "vote": decision.get("vote"),
            "reason": decision.get("reason")
        }
            