# DAO holds treasury 
#proposal is such that briber recieves portion of treasury
class Treasury:
    def __init__(self, proposal=1000):
        self.proposal = proposal
        self.holdings = [200, 900, 200, 200, 200] 
    
    
    #100 tokens are distributed among 5 voters, with one whale holding 900 tokens and the rest holding 200 each. The proposal is set to 1000, which is the amount the briber wants to extract from the treasury.
    #equilibrium 200/1700*1000 
    
class DAO:
    def __init__(self, treasury_balance, members):
        self.treasury_balance = treasury_balance
        self.members = members
        self.proposals = []
    
    