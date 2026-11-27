import VotingGame from voting_game
import VoterAgent from Agent
import BriberAgent from Briber
import Proposal from DAOTreasury

class gameArena:
    #used to generate voting profile and briber behavior to run game
    def __init__(self, holdings):
        self.num_players = 5 # we can later make this configurablw 
        self.holdings=holdings
    def runGame():
        #outline the game
        #get briber agent bribes
        
        Propsal= Proposal()
        BriberAgent= BriberAgent()
        offers=BriberAgent.generate_offers(Proposal)
        agents=[]
        for i in range(self.num_players):
            agents.append(Agent(self.holdings[i]))
                
            
        
         