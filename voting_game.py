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
    def __init__(self, holdings, bribe_offers, proposal, bribe_deposit):
        self.holdings = holdings
        self.bribe_offers = bribe_offers
        self.proposal = proposal
        self.bribe_deposit = bribe_deposit
    
def payoff_eval(game, voting_profile):
    V = sum(game.holdings)
    Y = sum(np.array(voting_profile)*np.array(game.holdings).T)
    
    proposal_outcome = bool(Y > V/2)
    offers = game.bribe_offers
    agent_payoffs =[]
    for i in range(len(game.holdings)):
        if proposal_outcome: #passed
            #a = voting_profile
            agent_payoffs.append(voting_profile[i]*offers[i]-game.proposal*(game.holdings[i]/V))
        else:
            agent_payoffs.append(-1*voting_profile[i]*game.bribe_deposit)

    briber_payoff = proposal_outcome*(game.proposal-sum([a*b for a,b in zip(offers, voting_profile)]))+(1-proposal_outcome)*(game.bribe_deposit)
    
    return voting_profile,agent_payoffs,briber_payoff



def enumerate_profiles(game):
    return [
        payoff_eval(game, votes)
        for votes in product((0, 1), repeat=5)
    ]
    

def find_equilibria(game, profiles):
    equilibria = []
    for profile in profiles:
        votes = profile[0]
        briber_payoff = profile[2]
        agent_payoff = profile[1]
        s = True

        for i in range(len(votes)):
            alternative = list(votes)
            alternative[i] = 1-alternative[i]
            deviation = payoff_eval(game, alternative)
            
            if(deviation[1][i]>agent_payoff[i]):
                s = False #useful deviation found
                break
        if s:
            equilibria.append((votes,agent_payoff,briber_payoff))
    
    return equilibria

    
game = VotingGame(
    holdings=(30, 5, 5, 5, 5),
    bribe_offers=(65, 15, 15, 15, 15),
    proposal=100,
    bribe_deposit=5
)

res = find_equilibria(game, enumerate_profiles(game))

print(f"Equilibrium \n Voting Profile: {[res[i][0] for i in range(len(res))]}, Agent Payoffs {[res[i][1] for i in range(len(res))]}, Briber Payoffs {[res[i][2] for i in range(len(res))]}")

