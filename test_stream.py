import requests
import json
import time
import uuid
import os
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv()

    token = os.getenv("GLOBEX_ACCESS_TOKEN")

    url = "http://127.0.0.1:8080/chat"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {
        "client_id": "globex",
        "session_id": str(uuid.uuid4()),
        "message": (
            "Compare Search CPA from November 23-29 "
            "with November 30-December 6, 2026. "
            "Analyze campaign and device contributions."
        )
    }

    start = time.time()

    with requests.post(
        url,
        headers=headers,
        json=payload,
        stream=True,
        timeout=180
    ) as response:

        response.raise_for_status()
        answer = ""
        completed = False

        for line in response.iter_lines(chunk_size=1):

            if line.startswith(b"data:"):

                event = json.loads(line[5:])
                if event["type"] == "error":
                    raise RuntimeError(event.get("message", "Chat stream failed"))
                if event["type"] == "answer":
                    answer = event["answer"]
                if event["type"] == "done":
                    completed = True
                elapsed = time.time() - start

                print(
                    f"[{elapsed:.2f}s]",
                    event,
                    flush=True
                )

        if not completed or not answer:
            raise RuntimeError("Chat stream ended without a complete answer")
        if not all(label in answer for label in ("Campaign drivers", "Device drivers", "PASSED")):
            raise RuntimeError("Missing verified campaign or device analysis")
