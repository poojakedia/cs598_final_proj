# Develop voting mechanism 
- 

https://github.com/scaleapi/agentenv-framework


# Agent payoffs and action set

Each agent can either vote No or Yes with a corresponding offer with a setup similar to a simultaneous bid auction where vote "No" is effectively a 0-value bid.

Payoff function for each agent:

Each agent has token holding t_i and receives a bribe offer b_i.

If the proposal passes, then each agent loses token amount proportional to their holdings.

Let's consider the amount being proposed to be transferred from DAO is an arbitrary amount P.

In the linear voting rule, each token corresponds to one vote so each agent casts h_i votes. 

The total holdings in the game correspond to the total number of votes in the game, V= sum_i=1^5 (h_i). Using majority-rule voting if total num of yes votes is greater than V/2, proposal passes.

With this we can construct a payoff function for each 
a representing action Yes/No:
total yes votes 
Y = sum_i^5 a_i*h_i

Proposal does not pass Y <= V/2
{
    -a_i*c_i
}

Proposal passes
{
    (a_i*b_i)-(h_i/V)*P
}

If the agent accepts the bribe they have to pay a small deposit c_i to the briber 

