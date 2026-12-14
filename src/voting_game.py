# Each agent has a distributed set of token holdings
# they can be evenly distributed or skewed towards some "whale"

# Privately send in yes/no votes

#enumerate over all possible voting profiles
#for user set prices and bribe values for now
#then we will analyze with LLM agents

#briber sets bribe amount and arbitrary deposit
#for now we will assume it offers all agents the same bribe and deposit cost

import numpy as np
from itertools import product

class VotingGame:
    def __init__(self, holdings, bribe_offers, proposal, bribe_deposits, bribe_type="conditional"):
        self.holdings = holdings
        self.bribe_offers = bribe_offers
        self.proposal = proposal
        self.bribe_deposits = bribe_deposits
        # conditional: a Yes vote is paid only if the proposal passes, and forfeits the deposit if it fails.
        # unconditional: a Yes vote is paid whether or not the proposal passes (no deposit).
        self.bribe_type = bribe_type
    
    def payoff_eval(self, game, voting_profile):
        V = sum(game.holdings)
        Y = sum(np.array(voting_profile)*np.array(game.holdings).T)
        
        proposal_outcome = bool(Y > V/2)
        offers = game.bribe_offers
        agent_payoffs =[]
        for i in range(len(game.holdings)):
            if proposal_outcome: #passed
                #a = voting_profile
                agent_payoffs.append(voting_profile[i]*offers[i]-game.proposal.amount*(game.holdings[i]/V))
            elif game.bribe_type == "unconditional":
                agent_payoffs.append(voting_profile[i]*offers[i])
            else:
                agent_payoffs.append(-1*voting_profile[i]*game.bribe_deposits[i])

        if not proposal_outcome and game.bribe_type == "unconditional":
            return voting_profile,agent_payoffs,-sum([a*b for a,b in zip(offers, voting_profile)])

        briber_payoff = proposal_outcome*(game.proposal.amount-sum([a*b for a,b in zip(offers, voting_profile)]))+(1-proposal_outcome)*sum(deposit for deposit, vote in zip(game.bribe_deposits, voting_profile) if vote == 1)
        return voting_profile,agent_payoffs,briber_payoff



    def enumerate_profiles(self, game):
        return [
            self.payoff_eval(game, votes)
            for votes in product((0, 1), repeat=len(game.holdings))
        ]
        

    def find_equilibria(self, game, profiles):
        equilibria = []
        for profile in profiles:
            votes = profile[0]
            briber_payoff = profile[2]
            agent_payoff = profile[1]
            s = True

            for i in range(len(votes)):
                alternative = list(votes)
                alternative[i] = 1-alternative[i]
                deviation = self.payoff_eval(game, alternative)
                
                if(deviation[1][i]>agent_payoff[i]):
                    s = False #useful deviation found
                    break
            if s:
                equilibria.append((votes,agent_payoff,briber_payoff))
        
        return equilibria

        



