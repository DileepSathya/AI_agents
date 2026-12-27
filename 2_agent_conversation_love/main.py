from agent_1 import agent_1
from agent_2 import agent_2

history = [
    ("creator", "Hello! first intoduce yourselves and start conversation.")
]

MAX_TURNS = 10

for turn in range(MAX_TURNS):
    print(turn)

    response_1 = agent_1(history)

    print("\nAgent 1:", response_1)

    history.append(("agent_1", response_1))

    response_2 = agent_2(history)

    print("\nAgent 2:", response_2)

    history.append(("agent_2", response_2))

print("\nComplete Conversation:")
for speaker, content in history:
    print(f"\n{speaker}: {content}")

print(history)