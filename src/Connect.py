import json
import requests
import numpy as np
import time

MODEL = "qwen3:1.7b"

def ask_agent(prompt):
    print("Prompt sent to agent...")
    start_time = time.perf_counter()
    
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.2
                }
            }, 
            timeout=180
        )
        
        elapsed = time.perf_counter() - start_time

        print(
            f"[LLM] Response received in {elapsed:.2f}s",
            flush=True
        )

        response.raise_for_status()

        content = response.json()["message"]["content"]
        return json.loads(content)
    except requests.exceptions.RequestException as e:
        elapsed = time.perf_counter() - start_time
        print(
            f"[ERROR] LLM timed out after {elapsed:.1f}s",
            flush=True
        )
        print(f"Error communicating with the agent: {e}")
        return {"vote": 0, "reason": "Error communicating with the agent."}
    