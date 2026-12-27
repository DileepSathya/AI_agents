import os

def file_reader(file_path: str) -> str:

    if not os.path.isfile(file_path):
        return "File invalid or not found"

    fd = os.open(file_path, os.O_RDONLY)

    try:
        chunks = []

        while True:
            read_bytes = os.read(fd, 4096)

            if not read_bytes:
                break

            chunks.append(read_bytes)

        content = b"".join(chunks)   # b helps to combine bytes using onlu "".join(chunks) combine strings

        return content.decode("utf-8")

    except UnicodeDecodeError:
        return "Error: File is not valid UTF-8 text."

    except OSError as e:
        return f"File reading error: {e}"

    finally:
        os.close(fd)


if __name__ == "__main__":
    path = r"D:\AI_play\file_manager_agent_2\read_only_tools\file_reader.py"

    print(file_reader(path))