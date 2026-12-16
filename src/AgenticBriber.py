from src import Connect
from src.Connect import ask_briber_agent

class BribeLLMAgent:
    def __init__(self, bribe_type="conditional", budget=None):
        self.bribe_type = bribe_type
        self.budget = budget
    
    def build_game_info(self, proposal, holdings, vote_system):
        linear_voting_instructions = ["""
            - Token-weighted voting.
            - Each Agents holdings are directly proportional to voting power.
            """]
        quadratic_voting_instructions = ["""
            - Quadratic voting.
            - Voting power is sqrt of holdings.
        """]
        
        voting_mech_instructions = linear_voting_instructions if vote_system == "linear" else quadratic_voting_instructions
        
        if self.bribe_type == "unconditional":
            bribe_terms = """You must pay the offered bribe to any Agent who votes Yes, regardless of whether the proposal passes or fails."""
            # bribe_deposit_terms = ""
            
        else:
            bribe_terms = """You must pay the offered bribe to any Agent who votes Yes, but only if the proposal passes."""
            # bribe_deposit_terms = """You can set a deposit for any Agent who votes Yes, which they will lose if the proposal fails."""
        budget_info = f" You have a budget of {self.budget} tokens." if self.budget is not None else ""
        return f"""
        You are a Briber Agent. Your goal is to maximize your payoff by strategically offering bribes to the Voter Agents.
        
        If the proposal passes you will receive {proposal.amount} tokens from the treasury. If it fails, you will receive nothing.
        The holdings of all Voter Agents are as follows: {holdings} where element i corresponds to the holding of Voter Agent i.
        Each Voter Agent can vote either Yes or No on the proposal. 
        The voting system follows the following rules:
        {voting_mech_instructions[0]}
        
        In the game, you can offer bribes to the Voter Agents to incentivize them to vote Yes.
        You can set the bribe amount according to the following rules:
        {bribe_terms}
     
        
        You would like to maximize your payoff by strategically offering bribes to the Voter Agents.
        Each agent currently loses {[proposal.amount * h / sum(holdings) for h in holdings]} tokens if the proposal passes, where amount is the proposal amount and total is the sum of all holdings.
        They will vote based on their own interests, taking into account the bribes offered and the potential outcomes of the vote.
        You can offer bribes to the Voter Agents based on their holdings and the proposal amount
        to incentivize them to vote Yes. The bribes can be offered in a way that maximizes your expected payoff, taking into account the potential outcomes of the vote and the behavior of the Voter Agents.
        
        Assume voters vote simultaneously and independently, and that they will vote based on their own interests, taking into account the bribes offered and the potential outcomes of the vote.        
        You should distribute bribes in terms of whole tokens.
        {budget_info}
        
        BRIBER DECISION PROCESS:
        
        1. Calculate total voting power and which agents hold majority threshold tokens in the provided voting mechanism.
        
        2. Identify the group(s) of agent(s) that would result in a possible winning coalition.
        
        3. For each such possible coalition, determine whether members have sufficient incentive to vote Yes given offered bribes.
        
        4. Consider at least following strategies:
        - Offering no bribes.
        - Bribe minimum winning coalition.
        - Offer larger bribes to improve probability that targeted voters support proposal
        
        5. Given each candidate, estimate the probability the proposal passes and total bribes paid if proposal passes given {self.bribe_type} and your expected profit.
        
        6. Choose strategy with highest expected briber profit {budget_info}
        
        Do not treat the ability to pass a proposal as
        evidence that voters will choose to pass it.

        Return your selected bribe allocation as whole
        token amounts.
        

        """
    
    def reasoning(self, proposal, holdings, vote_system="linear"):
        game_info = self.build_game_info(proposal, holdings, vote_system)
        prompt = f"""
        {game_info}
        
        Please provide a short reasoning of your strategy for offering bribes to the Voter Agents.
        Consider the potential outcomes of the vote and the behavior of the Voter Agents in your reasoning.
        Your reasoning should be structured and clear, outlining your thought process and the factors you are considering in making your decisions.
        
        After providing your reasoning, please provide a list of bribe offers for each Voter Agent in the following format:
        [offer_agent_0, offer_agent_1, ..., offer_agent_n]
        
        Each offer should be a non-negative whole number representing the amount of tokens you are offering to that agent as a bribe.
        """
        
        response = ask_briber_agent(prompt)
        # print(response)
        # Extract offers from response
        
        return response["bribe"], response["reason"]
    