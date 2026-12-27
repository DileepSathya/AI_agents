import os

def find_file(file_name: str,
              search_path: str = "." 
              )-> list[str]:

    """
    Read-only file search tool.
    Args:
        filename: Full or partial filename to search for.
        search_path: Directory to search inside.

    Returns:
        List of matching absolute file paths.
    
    """

    results = []
    if not os.path.isdir(search_path):
        return ['Error search directory does not exist']

    filename = file_name.lower()

    for root,dirs,files in os.walk(search_path):
        for file in files:
            if filename in file.lower():
                results.append(os.path.abspath(os.path.join(root, file)))


    return results





if __name__== "__main__":
    print(find_file ("find_file_or_app.py","D:/AI_play"))