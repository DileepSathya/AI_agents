from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL",
    base_url="http://localhost:12434/engines/llama.cpp/v1",
    api_key="docker",  # Required by the client, ignored locally
    extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    streaming=True,
    temperature=0.7,
)

# 1. Initialize history OUTSIDE the loop so memory persists
messages = [
    ("system", "You are a helpful assistant."),
]

while True:
    user_input = input("\nYou: ")

    # 2. Add an exit condition so you can leave the loop
    if user_input.strip().lower() in {"exit", "quit"}:
        break

    messages.append(("user", user_input))

    print("Assistant: ", end="", flush=True)
    full_response = ""

    # 3. Stream chunks and accumulate them for memory
    for chunk in llm.stream(messages):
        print(chunk.content, end="", flush=True)
        full_response += chunk.content

    print()  # Newline after stream finishes
    messages.append(("assistant", full_response))

print("\nFull Chat History:", messages)
