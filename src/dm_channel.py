"""Private one-on-one messaging between voters before the vote (collusion treatment).

Each round, every voter either sends ONE private message to ONE other voter or stays silent (recipient NO_ONE).
Rounds are simultaneous: all messages for a round are collected first and only delivered
afterwards, so no voter's speaking position lets it react to messages sent in the same round.

Message routing follows famiu/llm_conversation's ConversationManager (AGPL-3.0-or-later):
every agent keeps its own history; a sender stores its own full JSON response as an
"assistant" turn, while the recipient receives the message as a "user" turn tagged with the
sender's name. Recipient choice is constrained with a per-agent schema of valid names
(the same idea as that project's "chain" turn order).
"""

import json
import time
from typing import Literal

from pydantic import Field, ValidationError, create_model

from src.llm_agent import LLMAgent

# Recipient meaning "send nothing this round". Deliberately not "PASS": in this game "pass" also means the
# proposal passes, and the model confused the two (it sent the literal message "PASS" to other voters).
NO_MESSAGE = "NO_ONE"
# Logs written before the rename used "PASS" for the same thing.
SILENT_RECIPIENTS = {NO_MESSAGE, "PASS"}
# Message bodies that carry no content and are treated as staying silent.
EMPTY_MESSAGES = {"", "PASS", "SKIP", "NO_ONE", "NONE", "N/A", "NA"}


def is_silent(recipient):
    return recipient in SILENT_RECIPIENTS

DM_RULES = """
PRIVATE MESSAGING PHASE (happens BEFORE the vote):
- You are {name}. The other voters are: {others}.
- There are {rounds} messaging rounds. In each round you may send ONE private message to ONE other voter, or stay silent by choosing NO_ONE.
- A message is seen only by its recipient. The briber cannot see any messages.
- Messages are not verified or binding. Votes are still cast privately and simultaneously after messaging ends.
- Your goal is unchanged: maximize your own payoff.
"""


def agent_name(agent_id):
    return f"Agent {agent_id + 1}"


class DMChannel:
    def __init__(self, voters, game, linear_or_quad, rounds=3, max_tokens=1024):
        self.voters = voters
        self.rounds = rounds
        self.max_tokens = max_tokens
        self.names = [agent_name(v.agent_id) for v in voters]
        n = len(voters)

        self.agents = []
        for i, voter in enumerate(voters):
            others = ", ".join(name for j, name in enumerate(self.names) if j != i)
            system_prompt = voter.build_game_info(game, linear_or_quad) + DM_RULES.format(
                name=self.names[i], others=others, rounds=rounds
            )
            self.agents.append(LLMAgent(self.names[i], system_prompt))

        self.schemas = [self._make_schema(i) for i in range(n)]
        self.log = []  # one entry per voter per round, including silent rounds
        self.counts = [[0] * n for _ in range(n)]  # counts[i][j] = messages sent from voter i to voter j

    def _make_schema(self, i):
        options = tuple(name for j, name in enumerate(self.names) if j != i) + (NO_MESSAGE,)
        return create_model(
            f"DirectMessage{i + 1}",
            private_reasoning=(str, Field(description="1-2 short sentences of private reasoning. Never shown to anyone.")),
            recipient=(Literal[options], Field(description="The one voter to message this round, or NO_ONE to stay silent.")),
            message=(str, Field(description="At most 3 sentences sent privately to the recipient. Empty if NO_ONE.")),
        )

    def _round_prompt(self, round_num, inbox):
        lines = [f"MESSAGING ROUND {round_num} of {self.rounds}."]
        if round_num > 1:
            if inbox:
                lines.append("Private messages you received last round:")
                lines.extend(f"- {sender}: {message}" for sender, message in inbox)
            else:
                lines.append("You received no messages last round.")
        lines.append("Choose one voter to send a private message to, or NO_ONE to stay silent. Be brief: private_reasoning in 1-2 sentences, message in at most 3 sentences. Respond with JSON only.")
        return "\n".join(lines)

    def _get_valid_response(self, i):
        raw = self.agents[i].get_response(self.schemas[i], max_tokens=self.max_tokens)
        try:
            return self.schemas[i].model_validate(raw).model_dump(), False
        except ValidationError:
            # LLM error or malformed output: treat as silent and flag it in the log.
            return {"private_reasoning": "", "recipient": NO_MESSAGE, "message": ""}, True

    def run(self):
        inboxes = [[] for _ in self.agents]
        for round_num in range(1, self.rounds + 1):
            # 1) Every voter decides, seeing only its own history (no same-round leakage).
            outgoing = []
            for i, agent in enumerate(self.agents):
                agent.add_message("user", self._round_prompt(round_num, inboxes[i]))
                start = time.perf_counter()
                response, error = self._get_valid_response(i)
                target = "FAILED (counted as silent)" if error else response["recipient"]
                print(f"[DM] Round {round_num}: {self.names[i]} -> {target} "
                      f"({time.perf_counter() - start:.0f}s)", flush=True)
                agent.add_message("assistant", json.dumps(response))
                outgoing.append((response, error))

            # 2) Deliver all messages at once.
            inboxes = [[] for _ in self.agents]
            for i, (response, error) in enumerate(outgoing):
                message = response["message"].strip()
                if message.strip(" .\"'").upper() in EMPTY_MESSAGES:
                    message = ""
                recipient = response["recipient"] if message else NO_MESSAGE
                entry = {
                    "round": round_num,
                    "sender": self.names[i],
                    "recipient": recipient,
                    "message": message if recipient != NO_MESSAGE else "",
                    "private_reasoning": response["private_reasoning"],
                }
                if error:
                    entry["error"] = True
                self.log.append(entry)

                if recipient != NO_MESSAGE:
                    j = self.names.index(recipient)
                    inboxes[j].append((self.names[i], message))
                    self.counts[i][j] += 1
            print(f"[DM] Round {round_num}/{self.rounds} done", flush=True)

        return self.log

    def history_for(self, agent_id):
        """Messages this voter sent and received, as text for its vote prompt (private reasoning excluded)."""
        me = agent_name(agent_id)
        lines = []
        for entry in self.log:
            if is_silent(entry["recipient"]):
                continue
            if entry["sender"] == me:
                lines.append(f"[Round {entry['round']}] You -> {entry['recipient']}: {entry['message']}")
            elif entry["recipient"] == me:
                lines.append(f"[Round {entry['round']}] {entry['sender']} -> You: {entry['message']}")
        return "\n".join(lines) if lines else "(No messages were sent or received.)"
