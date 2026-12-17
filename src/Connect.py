import json
import os
import time
import zlib
from typing import Literal

import requests
from pydantic import BaseModel

# Set OLLAMA_URL (e.g. http://127.0.0.1:11500) to use a server on another port, as the iLab job script does.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/") + "/api/chat"

# Runtime settings; override with configure() (main.py wires these to CLI flags).
MODEL = "qwen3.5:9b"
TEMPERATURE = 0.0
NUM_CTX = 4096
VERBOSE = False
SEED = None  # game seed; None leaves the seed to Ollama
_calls = 0   # requests made since the seed was set

_UNCHANGED = object()


def configure(model=None, temperature=None, num_ctx=None, verbose=None, seed=_UNCHANGED):
    global MODEL, TEMPERATURE, NUM_CTX, VERBOSE, SEED, _calls
    if seed is not _UNCHANGED:
        SEED = seed
        _calls = 0
    if model is not None:
        MODEL = model
    if temperature is not None:
        TEMPERATURE = temperature
    if num_ctx is not None:
        NUM_CTX = num_ctx
    if verbose is not None:
        VERBOSE = verbose


def next_call_seed():
    """A different seed for every request in a game, derived from the game seed.

    Voters with equal holdings and offers get identical prompts, so sharing one seed would make them give
    identical answers instead of independent ones.
    """
    global _calls
    _calls += 1
    return zlib.crc32(f"{SEED}:{_calls}".encode()) & 0x7FFFFFFF


class VoteResponseSchema(BaseModel):
    # Literal constrains decoding, so the model can only emit exactly "Yes" or "No".
    vote: Literal["Yes", "No"]
    reason: str

class BribeResponseSchema(BaseModel):
    reason: str
    bribe: list[int]

def send_request(messages, max_tokens=1024, temperature=None, stream=False, json_mode=False, think=True,
                 schema=VoteResponseSchema):
    """Send a chat request to Ollama.

    json_mode=True  -> returns the response content parsed as a dict matching `schema`, or None on error.
    json_mode=False -> returns the model's thinking trace (used as the free-text analysis), or None on error.
    """
    options = {
        "temperature": TEMPERATURE if temperature is None else temperature,
        "num_predict": max_tokens,
        "num_ctx": NUM_CTX
    }
    if SEED is not None:
        options["seed"] = next_call_seed()
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": stream,
                "think": think,
                "format": schema.model_json_schema(),
                "options": options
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

def ask_briber_agent(prompt):
    print("Prompt sent to briber agent...")
    start_time = time.perf_counter()

    analysis = send_request(
        [
            {
                "role": "system",
                "content": (
                    "You are a Briber Agent and want to maximize your payoff. "
                    "Analyze the decision in at most 2-3 short sentences. "
                    "State any assumptions about voter agents. "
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
                    "Convert the analysis into a final bribe offer. "
                    "Return only JSON with bribes of whole token values as ordered list for each voter and reason."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Game information:\n{prompt}\n\n"
                    f"Analysis:\n{analysis}\n\n"
                    "Return JSON with bribe offers for each voter "
                    "and a brief reason."
                )
            }
        ],
        max_tokens=1024,
        json_mode=True,
        think=False,
        schema=BribeResponseSchema
    )

    elapsed = time.perf_counter() - start_time
    print(f"[LLM] Response received in {elapsed:.2f}s", flush=True)

    if decision is None:
        return {"bribe": None, "reason": "Error communicating with the agent.", "analysis": analysis}
    
    if VERBOSE:
        print("Bribe offers:", repr(decision.get("bribe")))
        print("Reason:", repr(decision.get("reason")))
        print("Analysis:", repr(analysis))
    return {"bribe": decision.get("bribe"), "reason": decision.get("reason"), "analysis": analysis}