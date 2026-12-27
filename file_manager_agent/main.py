import os
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from read_only_tools.find_file_or_app import find_file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SYSTEM_PROMPT = """
You are a helpful AI assistant with access to read-only filesystem tools.

RULES:
1. You can search for files using find_file.
2. Never claim that you found a file unless the tool confirms it.
3. Use tools when the user asks you to locate files.
4. Never modify, create, or delete files.
5. If a file cannot be found, clearly tell the user.
6. Do not invent file paths.
"""

llm = ChatOpenAI(
    model="hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL",
    base_url="http://localhost:12434/engines/llama.cpp/v1",
    api_key="docker",
    extra_body={
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    },
    streaming=False,
    temperature=0.3,
)


@tool

def search_file(
    filename: str,
    searchpath: str =""
):
    """
    Search for files by full or partial filename.

    Args:
        filename: Full or partial filename.
        extension: Optional extension such as .py, .json, .txt.
        search_path: Directory to search. Defaults to the project directory.

    This is a read-only tool.
    """
    if not searchpath:
        searchpath = BASE_DIR
    results = find_file(
        file_name=filename,
        search_path=searchpath
    )
    if not results:
        return "No matching files found."

    return "\n".join(results)

tools = [search_file]

llm_with_tools = llm.bind_tools(tools)

tool_map = {
    tool.name: tool
    for tool in tools
}

def agent (user_input : str) -> str:
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_input)
    ]

    Max_iter = 5
    for _ in range(Max_iter):

        response = llm_with_tools.invoke(messages)
        messages.append(response)
        

        if not response.tool_calls:
            return response.content

        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            if tool_name not in tool_map:
                result = "Error: Unknown tool."
            else:
                try:
                    result = tool_map[tool_name].invoke(tool_args)
                except Exception as e:
                    result = f"Tool execution error: {str(e)}"

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )

    return "Maximum tool-call iterations reached."


# ==========================================
# MAIN LOOP
# ==========================================

if __name__ == "__main__":


    print("AI Agent Started")
    print("Type 'exit' to quit.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("Agent: Goodbye!")
            break

        if not user_input:
            continue

        try:
            response = agent(user_input)
            print(f"\nAgent: {response}\n")

        except Exception as e:
            print(f"\nError: {e}\n")
