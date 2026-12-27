import json
import os
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage,HumanMessage,ToolMessage,message_to_dict
from read_only_tools.file_finder import find_file
from read_only_tools.file_reader import file_reader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SYSTEM_PROMPT = """
You are a helpful AI assistant with access to read-only filesystem tools.

RULES:

1. Use Search_file when the user asks to locate files.
2. Use read_file when the user asks to read files.
3. If the filename or search criteria are missing or ambiguous,
   ask the user for clarification.
4. Never invent filenames or file paths.
5. Never modify, create, or delete files.
6. Never claim that you found a file unless the tool confirms it.
7. If multiple files match, ask the user which one they mean
   when the intended file cannot be determined.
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
def Search_file(
    filename:str,
    searchpath:str ="."
    )-> str:
    """
        Search for files by full or partial filename.
    
        Args:
            filename: Full or partial filename.
            extension: Optional extension such as .py, .json, .txt.
            search_path: Directory to search. Defaults to the project directory.
    
        This is a read-only tool.
        Constraints :
            if the file name is empty or non text string please ask the user again to clearly speify the file name
    """
    if not searchpath:
          searchpath=BASE_DIR

    results = find_file(
         file_name=filename,
         search_path=searchpath
    )
    if not results:
             return "No matching files found."
     
    return "\n".join(results)

@tool
def read_file(filepath: str) ->str:
    """
        read the file contents and return what are contents of the file.
        describe the type of file, contents of the file.
         
            Args:
                filename: Full file path.

        This is a read-only tool.
        """

    results = file_reader(
         file_path=filepath
    )

    if not results:
        return "file contents are empty."

    return results

tools = [Search_file,read_file]

llm_with_tools = llm.bind_tools(tools)

tool_map = {
      tool.name : tool
      for tool in tools
}

conversation_history =[
      SystemMessage(SYSTEM_PROMPT)
]
def agent(user_input: str) -> str:

    conversation_history.append(HumanMessage(user_input))

    MAX_ITER = 5
    MAX_READ_CALLS = 2

    for _ in range(MAX_ITER):

        response = llm_with_tools.invoke(conversation_history)

        conversation_history.append(response)

        # No tool calls: return the final answer
        if not response.tool_calls:
            return response.content
        if response.tool_calls:
            print(response.content)

        read_count = 0

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            if tool_name not in tool_map:

                result = "Error: Unknown tool."

            elif tool_name == "read_file":

                if read_count >= MAX_READ_CALLS:

                    result = (
                        "Error: Maximum file reading limit reached. "
                        "You can read only 2 files per response."
                    )

                else:
                    read_count += 1

                    try:
                        result = tool_map[tool_name].invoke(tool_args)

                    except Exception as e:
                        result = f"Tool execution error: {str(e)}"

            else:

                try:
                    result = tool_map[tool_name].invoke(tool_args)

                except Exception as e:
                    result = f"Tool execution error: {str(e)}"

            # Return the tool result to the LLM
            conversation_history.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )

    return "Maximum iteration limit reached."

def save_json(conversation_history):

    serialized_history = [
        message_to_dict(message)
        for message in conversation_history
    ]

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(
            serialized_history,
            f,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":


    print("AI Agent Started")
    print("Type 'exit' to quit.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("Agent: Goodbye!")
            save_json(conversation_history)
            break

        if not user_input:
            continue

        try:
            response = agent(user_input)
            print(f"\nAgent: {response}\n")

        except Exception as e:
            print(f"\nError: {e}\n")
