import json
import os
from typing import Any

base_directory = os.path.dirname(os.path.abspath(__file__))

json_response_schemas: dict[str, Any] = {}

for folder_name in os.listdir(base_directory):
    subdirectory = os.path.join(base_directory, folder_name)
    json_response_schemas[folder_name] = {}
    if os.path.isdir(subdirectory):
        for filename in os.listdir(subdirectory):
            if filename.endswith('.json'):
                file_path = os.path.join(subdirectory, filename)
                with open(file_path, encoding='utf-8') as file:
                    json_response_schemas[folder_name][filename] = json.load(file)
    # else:
    # logger.error(f"Subdirectory {subdirectory} is not a directory")
