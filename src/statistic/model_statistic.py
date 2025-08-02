from src.infos import model
from src import config_manager

def generate(model_name: str) -> dict:
    model_info = model.retrieve_model_info(model_name, config_manager.get_value("OLLAMA_HOST"));

    param_count = model_info.get("model_info", {}).get("general.parameter_count", None)
    architecture = model_info.get("model_info", {}).get("general.architecture", None)
    quant = model_info.get("details", {}).get("quantization_level", None)
    family = model_info.get("details", {}).get("family", None)
    context_length = extract_context_length(model_info)
    embedding_length = extract_embedding_length(model_info)
    temperatur = extract_temperature(model_info)
    capabilities = extract_model_capabilities(model_info)

    metadata = {
        "param_count": param_count,
        "architecture": architecture,
        "quantization": quant,
        "family": family,
        "context_length": context_length,
        "embedding_length": embedding_length,
        "temperatur": float(temperatur) if temperatur is not None else 0.0,
        "capabilities": capabilities
    }

    return metadata

def extract_context_length(model_info):
    info = model_info.get("model_info", {})
    for key, val in info.items():
        if "context_length" in key.lower():
            return val
    return None

def extract_embedding_length(model_info):
    info = model_info.get("model_info", {})
    for key, val in info.items():
        if "embedding_length" in key.lower():
            return val
    return None

def extract_temperature(model_info: dict) -> float:
    if isinstance(model_info, dict):
        if isinstance(model_info.get("parameters"), dict):
            return model_info.get("parameters", {}).get("temperature", None)
    return None

def extract_model_capabilities(model_info: dict) -> list:
    return model_info.get("capabilities", [])