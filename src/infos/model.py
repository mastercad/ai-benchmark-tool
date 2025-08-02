import requests

def retrieve_model_info(model_name: str, host: str) -> dict:
    try:
        res = requests.post(
            f"{host}/api/show",
            json={"name": model_name},
            timeout=10
        )
        res.raise_for_status()
        return res.json()
    except Exception as e:
        print(f"⚠️ Fehler beim Abrufen von Model-Infos für {model_name}: {e}")
        return {}
