from app.memory.store import get_session_agent

with get_session_agent("acme", "test001") as (agent, config):

    state = agent.get_state(config)

    messages = state.values.get("messages", [])

    print("Total stored messages:", len(messages))

    for message in messages:
        print(message.type, str(message.content)[:100])

with get_session_agent("globex", "test001") as (agent, config):

    state = agent.get_state(config)

    messages = state.values.get("messages", [])

    print("Globex stored messages:", len(messages))