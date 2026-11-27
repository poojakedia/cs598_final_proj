from src.voting_game import VotingGame, enumerate_profiles, find_equilibria
from src.Agent import VoterAgent
from src.Briber import BriberAgent
from src.DAOTreasury import Treasury

class gameArena:
    #used to generate voting profile and briber behavior to run game
    def __init__(self):
        self.num_players = 5 # we can later make this configurablw 
    def runGame(self):
        #outline the game
        #get briber agent bribes
        
        Treasury_Sample= Treasury()
        BriberAgent_Sample= BriberAgent()

        agents=[]
        for i in range(self.num_players):
            agents.append(VoterAgent(Treasury_Sample.holdings[i], i))
        
        offers=BriberAgent_Sample.generate_offers(Treasury_Sample.holdings, Treasury_Sample.proposal)
        deposit = BriberAgent_Sample.generate_deposit(Treasury_Sample.holdings, Treasury_Sample.proposal)
        holdings = Treasury_Sample.holdings
        game = VotingGame(Treasury_Sample.holdings, offers, Treasury_Sample.proposal, deposit)
        
        decisions=[]
        for agent in agents:
            decision=agent.reasoning(game)
            decisions.append(decision)
            
        voting_profile=[d["vote"] for d in decisions]
        profiles=enumerate_profiles(game)
        equilibria=find_equilibria(game, profiles)
        
        print("Voting Profile:", voting_profile)
        print("Equilibria:", equilibria)
        print("Agent Decisions:", decisions)
        


        
            
            
            
                
            
        
         