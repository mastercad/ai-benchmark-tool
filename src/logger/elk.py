import os
import json
import re
from datetime import datetime
from pathlib import Path

from src import config_manager

def log_result(model_name: str, result: dict):
    log_file_name = generate_result_filename(model_name, result["fname"], result["timestamp"], 1)+".json"
    log_file_path_name = os.path.join(config_manager.get_value("ELK_LOGS_DIR"), log_file_name)
    with open(log_file_path_name, 'w') as file:
        json.dump(result, file)
        file.write('\n')

    print(f"    📄 Log gespeichert unter: {log_file_path_name}")

def generate_result_filename(model_name: str, testcase_filename: str, timestamp: str, index: int) -> str:
    testcase_name = remove_extension_from_filename(testcase_filename)
    return sanitize_filename(f"ki_benchmark_{timestamp}_{model_name}_{index:03d}_{testcase_name}")

def remove_extension_from_filename(filename: str) -> str:
    return Path(filename).stem

def sanitize_filename(name: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)
