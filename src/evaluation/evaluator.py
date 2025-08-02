import requests
import re

from src.extractors import json_extractor
from src import config_manager

REQUIRED_KEYS = {
    "verständnis",
    "qualität",
    "vollständigkeit",
    "laufzeit",
    "konsistenz",
    "linter_score",
    "edit_score"
}

CATEGORY_WEIGHTS = {
    "verständnis": 3,
    "qualität": 5,
    "vollständigkeit": 4,
    "edit_score": 5,
    "laufzeit": 1,
    "konsistenz": 2
}

def evaluate_response_locally(chat: str, duration: float, instruction: str = "Bewerte die folgende Modellantwort zu einer Programmieraufgabe anhand dieser Kriterien mit Gewichtung:", language: str = "deutsch") -> dict:
    weight_text = format_weights(CATEGORY_WEIGHTS)
    eval_prompt = f"""
{instruction}

{weight_text}

Du bekommst:
- Die ursprüngliche Aufgabe (Prompt)
- Die Antwort des Modells
- Die Laufzeit der Antwort (in Sekunden)

Antworte ausschließlich im folgenden JSON-Format und nur auf {language.strip()}:

- Alle Property-Namen müssen in **doppelten Anführungszeichen** stehen
- Backslashes `\` müssen korrekt escaped werden (also `\\`)
- Kein Text außerhalb des JSON!

{{
  "verständnis": <0-10>,
  "qualität": <0-10>,
  "vollständigkeit": <0-10>,
  "laufzeit": <0-10>,
  "konsistenz": <0-10>,
  "linter_score": <0 oder 1>,
  "edit_score": <0-10>,
  "kommentar": "<optionaler Freitextkommentar>"
}}

{chat.strip()}

### Antwortzeit: {duration:.2f}s
"""

    try:
        response = requests.post(
            f"{config_manager.get_value('EVALUATOR_HOST')}/api/generate",
            json={
                "model": config_manager.get_value("EVALUATOR_MODEL"),
                "prompt": eval_prompt,
                "stream": False
            },
            timeout=120
        )
        response.raise_for_status()
        raw_output = response.json().get("response", "").strip()

        match = re.search(r"{.*}", raw_output, re.DOTALL)
        if not match:
            raise ValueError(f"❌ Keine gültige JSON-Antwort gefunden: {raw_output[:200]}")

        parsed, rest_text = json_extractor.extract_json_and_rest(raw_output)

        # Optionale Anreicherung
        if rest_text:
            parsed["kommentar"] = rest_text

        if not REQUIRED_KEYS.issubset(parsed.keys()):
            raise ValueError(f"⚠️ Unvollständige Bewertung: {parsed}")

        return parsed

    except Exception as e:
        print(f"⚠️ Fehler bei der Bewertung mit LLM: {e}")
        return {
            "verständnis": 0.0,
            "qualität": 0.0,
            "vollständigkeit": 0.0,
            "laufzeit": float(duration),
            "konsistenz": 0.0,
            "linter_score": 0.0,
            "edit_score": 0.0,
            "kommentar": f"Bewertung fehlgeschlagen: {e}"
        }

def format_weights(weights: dict) -> str:
    lines = []
    for k, v in weights.items():
        lines.append(f"- {k} (Gewichtung: {v})")
    return "\n".join(lines)
