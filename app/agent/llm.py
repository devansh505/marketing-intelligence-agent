import os
from collections import deque
from threading import Lock
from time import monotonic
from openai import RateLimitError
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


def get_llm():
    return ChatOpenAI(
        model=os.environ["LLM_MODEL"],
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.environ["LLM_BASE_URL"],
        temperature=0,
        max_retries=0,
        timeout=60
    )

_requests = deque()
_lock = Lock()
_retry_after = 0.0


class ModelBusy(Exception):
    pass


def invoke_model(model, messages):
    """Bound calls across sessions within this backend process."""
    global _retry_after
    with _lock:
        now = monotonic()
        while _requests and now - _requests[0] >= 60:
            _requests.popleft()
        if now < _retry_after or len(_requests) >= 10:
            raise ModelBusy
        _requests.append(now)
    try:
        return model.invoke(messages)
    except RateLimitError as exc:
        with _lock:
            _retry_after = monotonic() + 60
        raise ModelBusy from exc
