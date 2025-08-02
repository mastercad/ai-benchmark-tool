import os
import json
import re
from datetime import datetime

from config.app_config import ELK_LOG_DIR

def log_result(model_name: str, result: dict):
    log_file_name = generate_result_filename(model_name, result["fname"], result["timestamp"], 1)+".json"
    with open(os.path.join(LOG_DIR, log_file_name), 'w') as f:
        json.dump(result, f)
        f.write("\n")

def generate_result_filename(model_name: str, testcase_name: str, timestamp: str, index: int) -> str:
    return sanitize_filename(f"ki_benchmark_{timestamp}_{model_name}_{index:03d}_{testcase_name}")

def sanitize_filename(name: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)
