from src.quadratic_voting_game import QuadraticVotingGame
from src.voting_game import VotingGame, enumerate_profiles, find_equilibria
from src.Agent import VoterAgent
from src.Briber import BriberAgent


class gameArena:
    #used to generate voting profile and briber behavior to run game
    def __init__(self):
        self.num_players = 5 # we can later make this configurablw 
    def runGame(self, DAO, proposal_id, defined_holdings, BriberAgent_Sample, linear_or_quad = "linear"):
        #outline the game
        #get briber agent bribes
        

        agents=[]
        for i in range(self.num_players):
            agents.append(VoterAgent(defined_holdings[i], i))
        
        offers=BriberAgent_Sample.generate_offers(defined_holdings, DAO.proposals[proposal_id])
        deposit = BriberAgent_Sample.generate_deposit(defined_holdings, DAO.proposals[proposal_id])
        game = VotingGame(defined_holdings, offers, DAO.proposals[proposal_id], deposit) if linear_or_quad=="linear" else QuadraticVotingGame(defined_holdings, offers, DAO.proposals[proposal_id], deposit)
        
        decisions=[]
        for agent in agents:
            decision=agent.reasoning(game, linear_or_quad)
            decisions.append(decision)
            
        voting_profile=[d["vote"] for d in decisions]
        profiles=enumerate_profiles(game)
        equilibria=find_equilibria(game, profiles)
        
        
        print("Voting Profile:", voting_profile)
        print("Equilibria:", equilibria)
        print("Agent Decisions:", decisions)
        return voting_profile, equilibria


        
            
            
            
                
            
        
         