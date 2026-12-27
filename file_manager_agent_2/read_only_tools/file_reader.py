import os

def file_reader(file_path: str) -> str:

    file_name = os.path.basename(file_path)
    extension = os.path.splitext(file_name)[1]

    not_allowed_file = [
        ".env",
        ".pyc"
    ]

    if not os.path.isfile(file_path):
        return "File invalid or not found"

    if file_name == ".env" or extension.lower() in not_allowed_file:
        return "File access denied"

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
    path = r"D:\AI_play\file_manager_agent_2\read_only_tools\__pycache__\file_reader.cpython-312.pyc"

    print(file_reader(path))