import json
from urllib import response
import requests
import numpy as np
import time
from pydantic import BaseModel

MODEL = "qwen3.5:9b"

class VoteResponseSchema(BaseModel):
    vote: str
    reason: str

def send_request(messages, max_tokens=1024, temperature=0.0, stream=False, json_mode=False, think=True):
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": MODEL,
                "messages": messages,
                "stream": stream,
                "think": think,
                "format": VoteResponseSchema.model_json_schema(),
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "num_ctx": 4096
                }
            },
            timeout=500
        )
        print("Thinking:", response.json().get("message", {}).get("thinking"))
        if json_mode:
            result = response.json()
            
            print("Full response:", result)
            print("Content:", repr(result.get("message", {}).get("content")))
            print("Thinking:", repr(result.get("message", {}).get("thinking")))
            
            content = response.json()["message"]["content"]
        
            return {"vote": json.loads(content).get("vote"), "reason": json.loads(content).get("reason")}
        return response.json().get("message", {}).get("thinking")
    
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with the agent: {e}")
        return {"vote": 0, "reason": "Error communicating with the agent."}
    
def ask_agent(prompt):
    print("Prompt sent to agent...")
    start_time = time.perf_counter()
    
    try:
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
                    "Return JSON with vote YES or NO "
                    "and a brief reason."
                )
            }
        ],
        max_tokens=1024,
        json_mode=True,
        think=False
        )
        
        elapsed = time.perf_counter() - start_time

        print(
            f"[LLM] Response received in {elapsed:.2f}s",
            flush=True
        )


        return {"vote": decision.get("vote"), "reason": decision.get("reason"), "analysis": analysis}
    
    except requests.exceptions.RequestException as e:
        elapsed = time.perf_counter() - start_time
        print(
            f"[ERROR] LLM timed out after {elapsed:.1f}s",
            flush=True
        )
        print(f"Error communicating with the agent: {e}")
        return {"vote": 0, "reason": "Error communicating with the agent."}
    