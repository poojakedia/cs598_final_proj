from src.quadratic_voting_game import QuadraticVotingGame
from src.voting_game import VotingGame
from src.Agent import VoterAgent
from src.dm_channel import DMChannel


def normalize_vote(vote):
    """Map an LLM vote to "Yes"/"No"; anything else (error, malformed) becomes None."""
    if isinstance(vote, str) and vote.strip().lower() in ("yes", "no"):
        return vote.strip().capitalize()
    return None


class gameArena:
    #used to generate voting profile and briber behavior to run game
    def __init__(self):
        self.num_players = 5

    def runGame(self, DAO, proposal_id, defined_holdings, BriberAgent_Sample, linear_or_quad="linear",
                chat=False, rounds=3, deposit_setting=True):
        self.num_players = len(defined_holdings)

        agents = [VoterAgent(defined_holdings[i], i) for i in range(self.num_players)]
        DAO.members = agents
        proposal = DAO.proposals[proposal_id]

        offers = BriberAgent_Sample.generate_offers(defined_holdings, proposal, linear_or_quad, deposit_setting)
        deposits = BriberAgent_Sample.generate_deposit(defined_holdings, offers, deposit_setting)
        game_class = VotingGame if linear_or_quad == "linear" else QuadraticVotingGame
        game = game_class(defined_holdings, offers, proposal, deposits, BriberAgent_Sample.bribe_type)

        # Optional collusion treatment: private 1-on-1 messaging before the vote.
        channel = None
        if chat:
            channel = DMChannel(agents, game, linear_or_quad, rounds=rounds)
            channel.run()

        decisions = []
        for agent in agents:
            dm_history = channel.history_for(agent.agent_id) if channel else None
            decisions.append(agent.reasoning(game, linear_or_quad, dm_history))

        voting_profile = [normalize_vote(d["vote"]) for d in decisions]
        # An invalid/missing vote counts as not voting Yes (equivalent to No under the Y > V/2 rule).
        numeric_profile = [1 if v == "Yes" else 0 for v in voting_profile]

        profiles = game.enumerate_profiles(game)
        equilibria = game.find_equilibria(game, profiles)
        equilibrium_profiles = [list(e[0]) for e in equilibria]
        _, agent_payoffs, briber_payoff = game.payoff_eval(game, numeric_profile)

        print("Voting Profile:", voting_profile)
        print("Equilibria:", equilibrium_profiles)

        return {
            "voting_profile": voting_profile,
            "numeric_profile": numeric_profile,
            "invalid_votes": [d["agent"] for d, v in zip(decisions, voting_profile) if v is None],
            "decisions": decisions,
            "offers": offers,
            "deposits": deposits,
            "dm_log": channel.log if channel else [],
            "dm_counts": channel.counts if channel else None,
            "equilibria": [
                {"profile": list(votes), "agent_payoffs": payoffs, "briber_payoff": b}
                for votes, payoffs, b in equilibria
            ],
            "llm_profile_is_psne": numeric_profile in equilibrium_profiles,
            "agent_payoffs": agent_payoffs,
            "briber_payoff": briber_payoff,
        }
