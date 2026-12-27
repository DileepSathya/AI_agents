import os

def file_reader(file_path: str) -> str:

    file_name = os.path.basename(file_path)
    extension = os.path.splitext(file_name)[1].lower()

    # Files that must not be read
    BLOCKED_FILES = {
        ".env",
    }

    BLOCKED_EXTENSIONS = {
        ".pyc",
        ".pyo",
    }

    # Directories that must not be accessed
    BLOCKED_FOLDERS = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        ".idea",
        ".vscode",
        "site-packages",
    }

    if not os.path.isfile(file_path):
        return "File invalid or not found"

    # File restrictions
    if file_name.lower() in BLOCKED_FILES:
        return "File access denied"

    if extension in BLOCKED_EXTENSIONS:
        return "File access denied"

    # Folder restrictions
    path_parts = os.path.normpath(file_path).split(os.sep)

    if any(
        folder.lower() in BLOCKED_FOLDERS
        for folder in path_parts
    ):
        return "Access denied: File belongs to a restricted folder"


    fd = os.open(file_path, os.O_RDONLY)

    try:
        chunks = []

        while True:
            read_bytes = os.read(fd, 4096)

            if not read_bytes:
                break

            chunks.append(read_bytes)

        content = b"".join(chunks)

        return content.decode("utf-8")

    except UnicodeDecodeError:
        return "Error: File is not valid UTF-8 text."

    except OSError as e:
        return f"File reading error: {e}"

    finally:
        os.close(fd)


if __name__ == "__main__":
    path = r"D:\AI_play\file_manager_agent_2\read_only_tools\__pycache__\file_finder.cpython-312.pyc"

    print(file_reader(path))