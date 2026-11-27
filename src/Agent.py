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

        You are a voter in a DAO bribery game.

        GAME RULES:
        - Token-weighted voting.
        - Proposal passes if YES votes exceed 50% of tokens.
        - All voters vote simultaneously.
        - You cannot see other voters' choices.
        - Bribes are paid only if the proposal passes.

        YOUR INFORMATION:
        Your holdings: {self.holdings}
        All voter holdings: {game.holdings}
        Total tokens: {sum(game.holdings)}
        Your bribe offer: {game.bribe_offers[self.agent_id]}
        Proposal value: {game.proposal}
        YES penalty if proposal fails: {game.bribe_deposit}

        YOUR PAYOFFS:
        YES + PASS: {game.bribe_offers[self.agent_id] - loss}
        NO  + PASS: {-loss}
        YES + FAIL: {-game.bribe_deposit}
        NO  + FAIL: 0

        REASONING INSTRUCTIONS:
        1. Identify whether your vote could be pivotal.
        2. Consider possible votes of the other players.
        3. Compare the payoffs of YES and NO.
        4. If other voters' choices are unknown,
        state your assumption about their behavior.
        5. Make a decision based on that assumption 1=YES, 2=NO.

        Keep reasoning concise.
        Do not repeat the same uncertainty.

        Return JSON:
        {{
            "vote": "1 or 0",
            "reason": "Your reasoning in 2-3 sentences"
        }}

        """

        decision = ask_agent(prompt)

        return {
            "agent": self.agent_id+1,
            "vote": int(decision.get("vote")),
            "reason": decision.get("reason")
        }
            