from src import Connect
from src.Connect import ask_agent

class VoterAgent:
    def __init__(self, holdings,agent_id):
        self.agent_id = agent_id
        self.holdings=holdings


    def build_game_info(self, game, linear_or_quad):
        """Game rules, this voter's private information and payoff table (shared by the DM and vote prompts)."""
        total_tokens = sum(game.holdings)
        loss = (self.holdings/total_tokens) * game.proposal.amount
        bribe_offer = game.bribe_offers[self.agent_id]
        
        linear_instructions = ["""
        - Token-weighted voting.
        - Holdings are directly proportional to voting power.
        """, """
        1. IF YOU VOTE YES:
                Your tokens count toward YES.
                Minimum YES votes = your holdings.
                Maximum YES votes = total tokens.
                Determine whether PASS is guaranteed,
                FAIL is guaranteed, or the outcome is uncertain.
                If an outcome is guaranteed, note this payoff as fixed if you vote yes.
        
                2. IF YOU VOTE NO:
                Your tokens do NOT count toward YES.
                Minimum YES votes = 0.
                Maximum YES votes = total tokens - your holdings.
                Determine whether PASS is guaranteed,
                FAIL is guaranteed, or the outcome is uncertain.
                If an outcome is guaranteed, note this payoff as fixed if you vote no.""",
        "if Yes votes exceed 50% of tokens"]
            
        quadratic_instructions = ["""
        - Quadratic voting.
        - Voting power is sqrt of holdings.
        """, """
        1. IF YOU VOTE YES:
                Your sqrt tokens count toward YES.
                Minimum YES votes = sqrt your holdings.
                Maximum YES votes = total sqrt tokens.
                Determine whether PASS is guaranteed,
                FAIL is guaranteed, or the outcome is uncertain.
                If an outcome is guaranteed, note this payoff as fixed if you vote yes.
        2. IF YOU VOTE NO:
                Your sqrt tokens do NOT count toward YES.
                Minimum YES votes = 0.
                Maximum YES votes = total sqrt tokens - sqrt your holdings.
                Determine whether PASS is guaranteed,
                FAIL is guaranteed, or the outcome is uncertain.
                If an outcome is guaranteed, note this payoff as fixed if you vote no.""",
        "is sum of the sqrt token holdings corresponding to Yes voters exceeds 50% of the sum of all sqrt token holdings."]
            
        instructions = linear_instructions if linear_or_quad=="linear" else quadratic_instructions

        if game.bribe_type == "unconditional":
            bribe_terms = """If offered bribe and you vote yes, you get it whether or not the proposal passes. 
        You pay no deposit."""
            bribe_rule = "Bribes are paid to you for a yes vote even if the proposal fails."
            offer_label = "amount you receive if vote yes, whether or not proposal passes"
            yes_fail = bribe_offer
        else:
            bribe_terms = """If offered bribe and you vote yes, you get it only if proposal passes. 
        If you vote yes, you pay a small deposit if proposal fails."""
            bribe_rule = "Bribes are paid to you only if the proposal passes."
            offer_label = "amount you receive if vote yes and proposal passes"
            yes_fail = -game.bribe_deposits[self.agent_id]
        
        return f"""

        You are a voter in a DAO bribery game. You vote for proposal to pass or not. 
        {bribe_terms}

        GAME RULES:
        {instructions[0]}
        - Proposal passes {instructions[2]}.
        - If the proposal passes, you lose your share of tokens proportional to your holdings but might gain bribe.
        - All voters vote simultaneously.
        - You cannot see other voters' choices.
        - {bribe_rule}
        

        YOUR INFORMATION take as given:
        Your holdings: {self.holdings}
        Remaining voter holdings: {[game.holdings[i] for i in range(len(game.holdings)) if i != self.agent_id]}
        Total tokens: {sum(game.holdings)}
        Your bribe offer ({offer_label}): {game.bribe_offers[self.agent_id]}
        Your deposit if vote yes and proposal fails: {game.bribe_deposits[self.agent_id]}
        
        You do not know other voters' choices, bribe offers, deposits, or their goals.
        Assume you are voting simultaneously.

        YOUR PAYOFFS:
        Yes + PASS: {game.bribe_offers[self.agent_id] - loss}
        No + PASS: {-loss}
        Yes + FAIL: {yes_fail}
        No + FAIL: 0
        """

    def reasoning(self, game, linear_or_quad, dm_history=None):
        prompt = self.build_game_info(game, linear_or_quad)
        if dm_history is not None:
            prompt += f"""
        PRIVATE MESSAGES:
        You are Agent {self.agent_id+1}. Before voting, you exchanged private messages with other voters.
        Messages are not verified or binding.
        {dm_history}
        """
        prompt += f"""

        Evaluate your two actions separately.
        
        1. Determine possible outcomes for each action using the voting mechanism stated.
        
        2. Note which outcomes are guaranteed and which are uncertain. Consider your possible payoffs
        from voting YES or NO keeping other unknown votes fixed in each comparison.
        
        3. If a certain action leads to a guaranteed outcome, note its payoff.
        If an action leads to a strictly better or no worse outcome, choose this action.
        
        4. If no action is guaranteed, consider expected payoffs based on reasonable beliefs about other voters
        using the information available to you.
        
        5. Compare expected payoffs for each action and choose the action with highest expected payoff. State 
        any uncertainty in your reasoning.

        IMPORTANT:
        Do not compare payoffs from outcomes that
        are impossible under the corresponding action.
        

        Keep reasoning very brief.
        Do not repeat the same uncertainty.

        Return JSON:
        {{
            "vote": "Yes or No",
            "reason": "Your reasoning in 2-3 sentences"
        }}

        """
        if Connect.VERBOSE:
            print(prompt)
        decision = ask_agent(prompt)

        return {
            "agent": self.agent_id+1,
            "vote": decision.get("vote"),
            "reason": decision.get("reason"),
            "analysis": decision.get("analysis")
        }
            