import json
import os

from src.converter import type_converter

DEFAULT_CONFIG = {
    "OLLAMA_HOST": os.environ.get("OLLAMA_HOST", "http://192.168.1.2:11434"),
    "EVALUATOR_HOST": os.environ.get("EVALUATOR_HOST", "http://host.docker.internal:11434"),
    "EVALUATOR_MODEL": "mistral:7b-instruct",
    "REQUESTS_DIR": "var/input/requests",
    "PROMPTS_DIR": "var/input/prompts",
    "SNIPPETS_DIR": "var/input/snippets",
    "RESULTS_DIR": "var/output/results",
    "REPORTS_DIR": "var/output/reports",
    "ELK_LOGS_DIR": "var/output/logs",
    "TIMEOUT": "120",
    "CLEANUP_REPORTS": False,
    "CLEANUP_LOGS": False,
    "CLEANUP_RESULTS": False
}

_config_path = "config/config.json"
_config_data = {}

def load_config(config_path: str = None):
    global _config_path, _config_data

    if config_path:
        _config_path = config_path

    if not os.path.exists(_config_path):
        save_config(DEFAULT_CONFIG)
        _config_data = DEFAULT_CONFIG.copy()
    else:
        with open(_config_path, "r") as file:
            _config_data = json.load(file)

def save_config(config: dict = None):
    global _config_data
    if config is None:
        config = _config_data

    with open(_config_path, "w") as file:
        json.dump(config, file, indent=4)

def get_config():
    return _config_data

def get_value(key: str, default = None, as_type = None):
    val = _config_data.get(key, default)
    if as_type == bool:
        return type_converter.to_bool(val)
    elif as_type == int:
        return type_converter.to_int(val, default=default if default is not None else 0)
    else:
        return val

def update_config(key: str, value):
    global _config_data
    _config_data[key] = value
    save_config()
