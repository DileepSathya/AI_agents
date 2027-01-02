
import json
import os
import time
from llm import llm_gemini

from langchain_core.tools import tool
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage,
    message_to_dict
)

from read_only_tools.file_finder import find_file
from read_only_tools.file_reader import file_reader

from write_tools.file_writer import write_file
from write_tools.create_dir import create_dir
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------



MAX_ITER = 5
MAX_READ_CALLS = 2

llm = llm_gemini


SYSTEM_PROMPT = """
You are a helpful AI assistant with access to filesystem tools.

TOOLS AND RULES:

1. Use Search_file when the user asks to locate files.
2. Use read_file when the user asks to read files.
3. Use file_write when the user asks to create, append, or write files.
4. Use create_directory when the user asks to create directories.

5. If the filename or search criteria are missing or ambiguous,
   ask the user for clarification.

6. Never invent filenames or file paths.

7. Never modify or delete files unless explicitly requested.
   Only create or modify files using the appropriate tools.

8. Never claim that you found a file unless the tool confirms it.

9. If multiple files match and the intended file cannot be
   determined, ask the user which one they mean.

10. Always explain the result of a tool operation accurately.

11. Never claim a tool operation succeeded if it returned an error.
"""





# --------------------------------------------------
# TOOL 1: SEARCH FILES
# --------------------------------------------------

@tool
def Search_file(
    filename: str,
    searchpath: str = "."
) -> str:
    """
    Search for files using full or partial filenames.

    Args:
        filename: Full or partial filename.
        searchpath: Directory to search. Defaults to project directory.
    """

    if not isinstance(filename, str) or not filename.strip():
        return "Error: Please provide a valid filename."

    try:


        results = find_file(
            file_name=filename,
            search_path=searchpath
        )

        if not results:
            return "No matching files found."

        return "\n".join(results)

    except Exception as e:
        return f"Search error: {str(e)}"


# --------------------------------------------------
# TOOL 2: READ FILE
# --------------------------------------------------

@tool
def read_file(filepath: str) -> str:
    """
    Read the contents of a file.

    Args:
        filepath: Full or relative file path.
    """

    try:



        if not os.path.isfile(filepath):
            return "Error: File does not exist."

        results = file_reader(
            file_path=filepath
        )

        if not results:
            return "File contents are empty."

        return results

    except Exception as e:
        return f"Read error: {str(e)}"


# --------------------------------------------------
# TOOL 3: WRITE FILE
# --------------------------------------------------

@tool
def file_write(
    filepath: str,
    action: str,
    content: str
) -> str:
    """
    Create, append, or overwrite a file.

    Args:
        filepath: File path.
        action: create, append, or write.
        content: Content to write.

    """

    try:

        if action not in ["create", "append", "write"]:
            return "Error: Invalid action."

        if not isinstance(content, str):
            return "Error: Content must be a string."

        if action == "create" and os.path.exists(filepath):
            return "Error: File already exists."

        result = write_file(
            file_path=filepath,
            action=action,
            content=content
        )

        return str(result)

    except Exception as e:
        return f"Write error: {str(e)}"


# --------------------------------------------------
# TOOL 4: CREATE DIRECTORY
# --------------------------------------------------

@tool
def create_directory(directory_path: str) -> str:
    """
    Create a new directory.

    Args:
        directory_path: Directory path to create.
    """

    try:


        if os.path.exists(directory_path):
            return "Error: Directory or file already exists."

        result = create_dir(directory_path)

        return str(result)

    except Exception as e:
        return f"Directory creation error: {str(e)}"


# --------------------------------------------------
# REGISTER TOOLS
# --------------------------------------------------

tools = [
    Search_file,
    read_file,
    file_write,
    create_directory
]

llm_with_tools = llm.bind_tools(tools)


tool_map = {
    current_tool.name: current_tool
    for current_tool in tools
}


# --------------------------------------------------
# CONVERSATION HISTORY
# --------------------------------------------------

conversation_history = [
    SystemMessage(content=SYSTEM_PROMPT)
]


# --------------------------------------------------
# RESPONSE EXTRACTION
# --------------------------------------------------

def extract_text(response):

    if isinstance(response.content, str):
        return response.content

    if isinstance(response.content, list):

        text_response = []

        for block in response.content:

            if (
                isinstance(block, dict)
                and block.get("type") == "text"
            ):
                text_response.append(block["text"])

        return "\n".join(text_response)

    return str(response.content)


# --------------------------------------------------
# AGENT EXECUTION
# --------------------------------------------------

def agent(user_input: str) -> str:

    conversation_history.append(
        HumanMessage(content=user_input)
    )

    read_count = 0

    for iteration in range(MAX_ITER):

        print("\nAgent: ", end="", flush=True)

        full_response = None
        text_response = ""

        # Stream response from LLM
        for chunk in llm_with_tools.stream(conversation_history):

            # Accumulate chunks to preserve tool calls
            if full_response is None:
                full_response = chunk
            else:
                full_response += chunk

            # Display only normal text, not thinking blocks
            if isinstance(chunk.content, str):
                if chunk.content:
                    print(chunk.content, end="", flush=True)
                    text_response += chunk.content

            elif isinstance(chunk.content, list):
                for block in chunk.content:
                    if (
                        isinstance(block, dict)
                        and block.get("type") == "text"
                    ):
                        text = block.get("text", "")
                        print(text, end="", flush=True)
                        text_response += text

        if full_response is None:
            return "Error: Empty model response."

        # Save complete assistant response
        conversation_history.append(full_response)

        # No tool calls: return final answer
        if not full_response.tool_calls:
            print()
            return text_response

        print("\n")

        # Execute tool calls
        for tool_call in full_response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            print(f"Executing tool: {tool_name}")

            if tool_name not in tool_map:

                result = "Error: Unknown tool."

            elif tool_name == "read_file":

                if read_count >= MAX_READ_CALLS:

                    result = (
                        "Error: Maximum file reading limit reached."
                    )

                else:
                    read_count += 1

                    try:
                        result = tool_map[tool_name].invoke(
                            tool_args
                        )

                    except Exception as e:
                        result = f"Tool execution error: {str(e)}"

            else:

                try:
                    result = tool_map[tool_name].invoke(
                        tool_args
                    )

                except Exception as e:
                    result = f"Tool execution error: {str(e)}"

            print(f"Tool result: {result}")

            conversation_history.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )

    return "Maximum iteration limit reached."

# --------------------------------------------------
# SAVE CONVERSATION HISTORY
# --------------------------------------------------

def save_json():

    serialized_history = [
        message_to_dict(message)
        for message in conversation_history
    ]

    history_path = os.path.join(
        BASE_DIR,
        "data.json"
    )

    with open(
        history_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            serialized_history,
            f,
            indent=4,
            ensure_ascii=False
        )

    print("Conversation history saved.")


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------
if __name__ == "__main__":

    print("AI Agent Started")
    print("Type 'exit' to quit.\n")

    while True:

        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit"]:

            print("Agent: Goodbye!")
            save_json()
            break

        if not user_input:
            continue

        start = time.perf_counter()

        try:

            agent(user_input)

            elapsed = time.perf_counter() - start

            print(f"\nTotal execution time: {elapsed:.2f}s\n")

        except Exception as e:

            elapsed = time.perf_counter() - start

            print(f"\nError: {str(e)}")
            print(f"Execution time: {elapsed:.2f}s\n")