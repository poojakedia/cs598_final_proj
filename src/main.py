

from src.gameArena import gameArena
from src.DAOTreasury import DAO, Proposal
from src.Briber import BriberAgent

print("Starting game")
proposal_amount = int(input("Define proposal amount: "))

user_defined_holdings = input("Define holdings: ")
defined_holdings = [int(x) for x in user_defined_holdings.split()]

briber_behavior = input("Define briber behavior: ")
BriberAgent_Sample = BriberAgent(briber_behavior)

MainDAO = DAO(100000, [], BriberAgent_Sample)
MainDAO.create_proposal(proposal_amount)

gameTest = gameArena()
voting_profile, eq = gameTest.runGame(MainDAO, 0, defined_holdings, BriberAgent_Sample, "linear")


convert = {"Yes": 1, "No": 0}
numeric_voting_profile = [convert[x] for x in voting_profile]

MainDAO.proposals[0].votes = numeric_voting_profile
MainDAO.execute_proposal(0, numeric_voting_profile, "linear")