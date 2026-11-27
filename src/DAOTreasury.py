# DAO holds treasury 
#proposal is such that briber recieves portion of treasury
class Treasury:
    def __init__(self, proposal=1000):
        self.proposal = proposal
        self.holdings = [200, 200, 200, 200, 200] 
    