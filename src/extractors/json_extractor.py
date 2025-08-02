import json
import re

def extract_first_json_block(text: str) -> str:
    depth = 0
    in_string = False
    start_index = None

    for i, char in enumerate(text):
        if char == '"' and (i == 0 or text[i - 1] != "\\"):
            in_string = not in_string
        if not in_string:
            if char == '{':
                if depth == 0:
                    start_index = i
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0 and start_index is not None:
                    return text[start_index:i+1]
    raise ValueError("❌ Kein gültiger JSON-Block gefunden.")

def extract_valid_json_block(text: str) -> str:
    depth = 0
    in_string = False
    escape = False
    start_index = None

    for i, char in enumerate(text):
        if char == '"' and not escape:
            in_string = not in_string
        elif char == '\\' and in_string:
            escape = not escape
            continue
        else:
            escape = False

        if not in_string:
            if char == '{':
                if depth == 0:
                    start_index = i
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0 and start_index is not None:
                    json_candidate = text[start_index:i+1]
                    try:
                        # Testen, ob es sich wirklich um valides JSON handelt
                        json.loads(json_candidate)
                        return json_candidate
                    except json.JSONDecodeError:
                        continue

    raise ValueError("❌ Kein valides JSON im LLM-Output gefunden.")

def extract_json_and_rest(text: str) -> tuple[dict, str]:
    depth = 0
    in_string = False
    escape = False
    start_index = None

    for i, char in enumerate(text):
        if char == '"' and not escape:
            in_string = not in_string
        elif char == '\\' and in_string:
            escape = not escape
            continue
        else:
            escape = False

        if not in_string:
            if char == '{':
                if depth == 0:
                    start_index = i
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0 and start_index is not None:
                    raw_json = text[start_index:i+1]

                    try:
                        raw_json = fix_decimal_commas_generic(raw_json)
                        raw_json = sanitize_content(raw_json)
                        parsed = json.loads(raw_json)
                        rest = text[i+1:].strip()
                        return parsed, rest
                    except json.JSONDecodeError as e:
                        raise ValueError(f"💥 JSON kann nicht geparst werden: {e}")

    raise ValueError("❌ Kein valider JSON-Block im LLM-Output gefunden.")

def sanitize_content(text: str) -> str:
    """
    Findet den Inhalt des 'kommentar'-Feldes und escapet ihn korrekt für JSON.
    """
    match = re.search(r'"kommentar"\s*:\s*"(.+?)"\s*(,|\n|\r|\})', text, re.DOTALL)
    if not match:
        return text

    original = match.group(1)
    
    # Richtiges Escaping für JSON:
    sanitized = (
        original.replace('\\', '\\\\')
                .replace('"', '\\"')
                .replace('\n', '\\n')
                .replace('\r', '')
    )

    return text.replace(original, sanitized)

def fix_decimal_commas_generic(json_string: str) -> str:
    """
    Ersetzt alle Kommata in numerischen Werten durch Punkte (z. B. 1,8 → 1.8),
    aber **nur außerhalb von Strings**.
    """
    def replacer(match):
        before = match.group(1)
        int_part = match.group(2)
        frac_part = match.group(3)
        return f"{before}{int_part}.{frac_part}"

    # RegEx:
    # - vor dem Zahlentoken kann ein : oder , stehen
    # - dann optionales Whitespace
    # - dann Ziffern, Komma, Ziffern (aber **nicht in Strings**!)
    pattern = r'([:\[,]\s*)(\d+),(\d+)'
    return re.sub(pattern, replacer, json_string)