from app.memory.store import get_session_agent

for session in ["api001", "api002", "api003"]:

    with get_session_agent("acme", session) as (agent, config):

        state = agent.get_state(config)

        messages = state.values.get("messages", [])

        print(session, ":", len(messages), "messages")