from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL",
    base_url="http://localhost:12434/engines/llama.cpp/v1",
    api_key="docker",  # Required by the client, ignored locally
    extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    streaming=True,
    temperature=0.7,
)

while True:
    messages = [
        ("user", input())
    ]

    response = llm.invoke(messages)

    messages.append(("assistant",response.content))

print(messages)