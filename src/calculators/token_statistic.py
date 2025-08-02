from src.infos import model
from src.calculators import token_count as token_count_calculator
from src import config_manager

ARCH_ENCODING_MAP = {
    "llama": "p50k_base",
    "mistral": "cl100k_base",
    "starcoder2": "cl100k_base",
    "codellama": "p50k_base",
    "phi": "r50k_base",
    "gemma": "cl100k_base"
}

def calculate_token_statistic(model_name, response_text, duration):
    model_info = model.retrieve_model_info(model_name, config_manager.get_value("OLLAMA_HOST"))
    tokenizer_name = retrieve_tokenizer_name_from_modelinfo(model_info)
    token_count = token_count_calculator.calculate_token_count(response_text, tokenizer_name)
    tokens_per_second = round(token_count / duration, 2) if duration > 0 else 0

    return {
        'token_count': token_count,
        'tokens_per_second': float(tokens_per_second)
    }

def retrieve_tokenizer_name_from_modelinfo(model_info: dict) -> str:
    arch = model_info.get("model_info", {}).get("general.architecture", "").lower()
    return ARCH_ENCODING_MAP.get(arch, "cl100k_base")
