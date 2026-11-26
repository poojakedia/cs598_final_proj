import json
import requests
import numpy as np

MODEL = "qwen3:4b"

def ask_agent(prompt):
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
        }
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]
    return json.loads(content)