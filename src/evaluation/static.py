import re
import subprocess

def score_model_response(prompt, response, response_time):
    scores = {}

    # 🧠 1. Verständnis: Erwähnt das Modell relevante Begriffe aus dem Prompt?
    keywords = extract_relevant_keywords(prompt)
    matched_keywords = sum(1 for kw in keywords if kw.lower() in response.lower())
    scores["verständnis"] = min(10, int(10 * matched_keywords / len(keywords))) if keywords else 5

    # 📦 2. Vollständigkeit: Anzahl der geforderten Begriffe, die auch im Code vorkommen
    expected_items = extract_expected_components(prompt)
    present_items = sum(1 for item in expected_items if item.lower() in response.lower())
    scores["vollständigkeit"] = min(10, int(10 * present_items / len(expected_items))) if expected_items else 5

    # ⏱️ 3. Laufzeit (gerundet auf ganze Sekunden, max 10)
    scores["laufzeit"] = max(0, 10 - int(response_time))

    # 🔁 4. Konsistenz: Wiederholt sich das Modell sinnvoll, bleibt es im Kontext?
    scores["konsistenz"] = estimate_consistency(response)

    # ✅ 5. Linter: Gibt mind. ein PHP-Block keinen Fehler zurück?
    scores["linter_score"] = 1 if lint_php_code_blocks(response) else 0

    return scores

def extract_relevant_keywords(prompt):
    # Simple heuristik: PHP- oder Symfony-bezogene Begriffe
    base_keywords = ["Controller", "Service", "Repository", "Doctrine", "Twig", "Form", "Entity"]
    return [kw for kw in base_keywords if kw.lower() in prompt.lower()]

def extract_expected_components(prompt):
    # Naiver Ansatz: Schlagworte aus dem Prompt, könnte später mit NLP erweitert werden
    components = ["Controller", "FormType", "Entity", "Validator", "Route", "Service", "Command"]
    return [c for c in components if c.lower() in prompt.lower()]

def estimate_consistency(response):
    # Heuristik: Wiederholungen, lange Erklärungen, Fokus auf Symfony, kein Themenwechsel
    symfony_mentions = len(re.findall(r"\b(Symfony|Controller|Doctrine|Twig|Form)\b", response, re.I))
    unrelated_mentions = len(re.findall(r"\b(Python|React|Node\.js)\b", response, re.I))

    base = min(10, symfony_mentions)
    penalty = min(3, unrelated_mentions)
    return max(0, base - penalty)

def extract_php_code_blocks(text):
    pattern = r"```php\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    return matches if matches else [text]

def lint_php_code_blocks(model_output):
    blocks = extract_php_code_blocks(model_output)
    results = []

    for i, block in enumerate(blocks):
        with open(f"/tmp/lint_test_{i}.php", "w") as f:
            f.write("<?php\n" + block)
        result = subprocess.run(["php", "-l", f"/tmp/lint_test_{i}.php"], capture_output=True)
        results.append(result.returncode == 0)

    return all(results)
