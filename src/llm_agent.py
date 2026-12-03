"""Stateful LLM agent with its own multi-turn message history.

Adapted from famiu/llm_conversation (src/llm_conversation/ai_agent.py):
https://github.com/famiu/llm_conversation, licensed under AGPL-3.0-or-later.

Changes from the original: responses are non-streaming and go through src.Connect.send_request
(the project's Ollama HTTP client), and each response is constrained to a Pydantic schema and
returned as a parsed dict.
"""

from src import Connect


class LLMAgent:
    """One conversational persona: a name plus a private message history starting with its system prompt."""

    def __init__(self, name, system_prompt):
        self.name = name
        self._messages = [{"role": "system", "content": system_prompt}]

    @property
    def system_prompt(self):
        return self._messages[0]["content"]

    @system_prompt.setter
    def system_prompt(self, value):
        self._messages[0]["content"] = value

    @property
    def messages(self):
        return list(self._messages)

    def add_message(self, role, content):
        """Append a message to the end of this agent's history ("user" for incoming, "assistant" for its own)."""
        self._messages.append({"role": role, "content": content})

    def get_response(self, schema, max_tokens=512, think=False):
        """Generate the next response from this agent's history. Returns a dict matching `schema`, or None on error."""
        return Connect.send_request(
            self._messages,
            max_tokens=max_tokens,
            json_mode=True,
            think=think,
            schema=schema,
        )
