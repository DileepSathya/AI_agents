import os

def read_file(
        file_name: str,
        search_path: str="."
)-> list[str]:
    result = []
    file_name = file_name.lower()
    if not os.path.isdir(search_path):
        return ["path invalid"]

    for root,dir,files in os.walk(search_path):

        for file in files:
            if file_name.lower() in file:
                result.append(os.path.abspath(os.path.join(root, file)))

    return result


if __name__=="__main__":
    read_file("file_reader", r"D:\AI_play")