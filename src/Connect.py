import json
import time
from typing import Literal

import requests
from pydantic import BaseModel

OLLAMA_URL = "http://localhost:11434/api/chat"

# Runtime settings; override with configure() (main.py wires these to CLI flags).
MODEL = "qwen3.5:9b"
TEMPERATURE = 0.0
NUM_CTX = 4096
VERBOSE = False


def configure(model=None, temperature=None, num_ctx=None, verbose=None):
    global MODEL, TEMPERATURE, NUM_CTX, VERBOSE
    if model is not None:
        MODEL = model
    if temperature is not None:
        TEMPERATURE = temperature
    if num_ctx is not None:
        NUM_CTX = num_ctx
    if verbose is not None:
        VERBOSE = verbose


class VoteResponseSchema(BaseModel):
    # Literal constrains decoding, so the model can only emit exactly "Yes" or "No".
    vote: Literal["Yes", "No"]
    reason: str


def send_request(messages, max_tokens=1024, temperature=None, stream=False, json_mode=False, think=True,
                 schema=VoteResponseSchema):
    """Send a chat request to Ollama.

    json_mode=True  -> returns the response content parsed as a dict matching `schema`, or None on error.
    json_mode=False -> returns the model's thinking trace (used as the free-text analysis), or None on error.
    """
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": stream,
                "think": think,
                "format": schema.model_json_schema(),
                "options": {
                    "temperature": TEMPERATURE if temperature is None else temperature,
                    "num_predict": max_tokens,
                    "num_ctx": NUM_CTX
                }
            },
            timeout=500
        )
        response.raise_for_status()
        result = response.json()
        message = result.get("message", {})
        if VERBOSE:
            print("Thinking:", message.get("thinking"))
        if json_mode:
            if VERBOSE:
                print("Content:", repr(message.get("content")))
            if result.get("done_reason") == "length":
                print(f"Warning: response hit the {max_tokens}-token limit and was cut off "
                      f"(content so far: {message.get('content', '')[:200]!r}...)")
            return json.loads(message["content"])
        return message.get("thinking")

    except (requests.exceptions.RequestException, ValueError, KeyError) as e:
        print(f"Error communicating with the agent: {e}")
        return None


def ask_agent(prompt):
    print("Prompt sent to agent...")
    start_time = time.perf_counter()

    analysis = send_request(
        [
            {
                "role": "system",
                "content": (
                    "You are a DAO voter and want to maximize your payoff. "
                    "Analyze the decision in at most 2-3 short sentences. "
                    "State any assumptions about other voters. "
                    "Avoid repetition."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=512
    )

    decision = send_request(
        [
            {
                "role": "system",
                "content": (
                    "Convert the analysis into a final vote. "
                    "Return only JSON with vote and reason."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Game information:\n{prompt}\n\n"
                    f"Analysis:\n{analysis}\n\n"
                    "Return JSON with vote Yes or No "
                    "and a brief reason."
                )
            }
        ],
        max_tokens=1024,
        json_mode=True,
        think=False
    )

    elapsed = time.perf_counter() - start_time
    print(f"[LLM] Response received in {elapsed:.2f}s", flush=True)

    if decision is None:
        return {"vote": None, "reason": "Error communicating with the agent.", "analysis": analysis}
    return {"vote": decision.get("vote"), "reason": decision.get("reason"), "analysis": analysis}
