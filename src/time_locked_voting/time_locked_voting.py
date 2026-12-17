import numpy as np
from itertools import product

class TimeLockedVotingGame:
    def __init__(self, holdings, bribe_offer, proposal, bribe_deposit, bribe_type="conditional"):
        self.holdings = holdings
        self.bribe_offer = bribe_offer
        self.proposal = proposal
        self.bribe_deposit = bribe_deposit
        self.bribe_type = bribe_type
        self.time_locked_holdings = [0] * len(holdings)
        self.current_round = 0
    
    def payoff_eval(self, game, voting_profile):
            V = sum([h for h in game.time_locked_holdings])
            Y = sum(np.array(voting_profile)*np.array(np.sqrt(game.time_locked_holdings).T))
            H = sum([h for h in game.holdings]) #loss is now in proportion to the holdings 
            proposal_outcome = bool(Y > V/2)
            offers = game.bribe_offers
            agent_payoffs =[]
            for i in range(len(game.holdings)):
                if proposal_outcome: #passed
                    #a = voting_profile
                    agent_payoffs.append(voting_profile[i]*offers[i]-game.proposal.amount*(game.holdings[i]/sum(game.holdings)))
                elif game.bribe_type == "unconditional":
                    agent_payoffs.append(voting_profile[i]*offers[i])
                else:
                    agent_payoffs.append(-1*voting_profile[i]*game.bribe_deposits[i])
    
            if not proposal_outcome and game.bribe_type == "unconditional":
                return voting_profile,agent_payoffs,-sum([a*b for a,b in zip(offers, voting_profile)])
    
            briber_payoff = proposal_outcome*(game.proposal.amount-sum([a*b for a,b in zip(offers, voting_profile)]))+(1-proposal_outcome)*sum(deposit for deposit, vote in zip(game.bribe_deposits, voting_profile) if vote == 1)
            
            return voting_profile,agent_payoffs,briber_payoff
    
    
    
    def enumerate_profiles(self,game):
        return [
            self.payoff_eval(game, votes)
            for votes in product((0, 1), repeat=len(game.holdings))
        ]
        

    def find_equilibria(self,game, profiles):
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