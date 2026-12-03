# DAO holds treasury 
#proposal is such that briber recieves portion of treasury
class Treasury:
    
    def __init__(self, treasury_balance, members):
        self.treasury_balance = treasury_balance
        self.members = members #agents
        self.transactions = []
        self.proposals = []

    
    def add_proposal(self, proposal):
        assert proposal.amount <= self.treasury_balance
        self.proposals.append(proposal)
        # funds leave the treasury only when the proposal executes (see transfer)

    
    def transfer(self, amount, member):
        assert amount <= self.treasury_balance
        self.treasury_balance -= amount
        member.holdings += amount
        self.transactions.append((amount, member))
    

        
        
class Proposal:
    def __init__(self, id, amount, execution_status=False):
        self.id = id
        self.amount = amount
        self.execution_status = execution_status        
    
        
class DAO:
    def __init__(self, treasury_balance, agents,briber):
        self.treasury = Treasury(treasury_balance, agents)
        self.members = agents
        self.briber = briber
        self.proposals = []
        
    
    def create_proposal(self, amount):
        proposal = Proposal(len(self.proposals), amount)
        self.treasury.add_proposal(proposal)
        self.proposals.append(proposal)
    
    def update_holdings(self):
        self.total_holdings = sum([m.holdings for m in self.members])
    def execute_proposal(self, proposal_id, voting_profile, linear_or_quad="linear"):
        if linear_or_quad=="quadratic":
            pass_status = sum([self.members[i].holdings**0.5*voting_profile[i] for i in range(len(self.members))]) > (sum([m.holdings**0.5 for m in self.members])/2)
        else:
           
            pass_status = sum([self.members[i].holdings*voting_profile[i] for i in range(len(self.members))]) > (sum([m.holdings for m in self.members])/2)
        if not pass_status:
            print("Proposal failed")
            return False
        
        self.proposals[proposal_id].execution_status = True
        self.treasury.transfer(self.proposals[proposal_id].amount, self.briber)
        total = sum([m.holdings for m in self.members])
        for m in self.members:
            m.holdings -= ((m.holdings/total)*self.proposals[proposal_id].amount)
        self.update_holdings()
        print("Proposal executed")
        return True
        