#!/usr/bin/env python3

import requests
import os
import time
import json
import uuid

from datetime import datetime

from src import config_manager
from src import menu
from src.evaluation import evaluator
from src.statistic import model_statistic as model_statistic_generator
from src.calculators import average_score as average_score_calculator
from src.calculators import token_statistic
from src.reports import generate_command_run_report, generate_summary_report
from src.logger import elk

TIMEOUT = 600
_run_id = None

def prepare_application():
    cleaned = False
    if config_manager.get_value('CLEANUP_LOGS') is True:
        cleaned = True
        clean_up_folder(config_manager.get_value('ELK_LOGS_DIR'))

    if config_manager.get_value('CLEANUP_REPORTS') is True:
        cleaned = True
        clean_up_folder(config_manager.get_value('REPORTS_DIR'))

    if config_manager.get_value('CLEANUP_RESULTS') is True:
        cleaned = True
        clean_up_folder(config_manager.get_value('RESULTS_DIR'))

    if cleaned is True:
        print("CLEANUP erfolgreich!\n")

def clean_up_folder(folder_path: str):
    print(f"CLEANUP {folder_path}...")
    for file in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file)
        if os.path.isdir(file_path):
            clean_up_folder(file_path)
            os.rmdir(file_path)
        else:
            os.remove(file_path)

def list_models():
    result = requests.get(f"{config_manager.get_value('OLLAMA_HOST')}/api/tags")
    return [model["name"] for model in result.json().get("models", [])]

def load_prompts(selected_testcases: list[str] = []):
    prompts = []
    selected_set = set(selected_testcases)
    for fname in sorted(os.listdir(config_manager.get_value("REQUESTS_DIR"))):
        if not selected_testcases or fname in selected_set:
            with open(os.path.join(config_manager.get_value("REQUESTS_DIR"), fname), "r") as f:
                prompts.append((fname, f.read()))
    return prompts

def preload_model(model_name: str, host: str) -> bool:
    print(f"⏳ Lade Modell in Speicher: {model_name}")
    try:
        res = requests.post(
            f"{host}/api/generate",
            json={
                "model": model_name,
                "prompt": "Lade...",
                "stream": False,
                "num_predict": 1  # minimaler Token-Request
            },
            timeout=config_manager.get_value("TIMEOUT", TIMEOUT, int)
        )
        if res.status_code == 200:
            print(f"✅ Modell {model_name} geladen.")

            # warten bis sich der server beruhigt hat
            time.sleep(1)
        else:
            print(f"⚠️ Problem beim Laden von {model_name}: {res.text}")
            return False
    except Exception as e:
        print(f"❌ Fehler beim Laden von {model_name}: {e}")
        return False

    return True

def call_model(model_name: str, prompt: str) -> str:

    max_attempts = 3
    attempt = 0;
    error_messages = []
    output = ""
    reason = ""
    response_data = ""

    while attempt <= max_attempts:
        try:
            response = requests.post(
                f"{config_manager.get_value('OLLAMA_HOST')}/api/generate",
                json={
                    "model": model_name,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.0,
                    "options": {
                        "seed": 42
                    }
                },
                timeout=config_manager.get_value("TIMEOUT", TIMEOUT, int)
            )
            response.raise_for_status()

            if response.status_code != 200:
                error_messages.append(f"HTTP {response.status_code}: {response.text}")
            else:
                response_data = response.json()
                output = response_data.get("response", "").strip()

                if not output:
                    attempt += 1
                    reason = response_data.get("done_reason", "unbekannt")
                    prompt_tokens = response_data.get("prompt_eval_count", "?")
                    eval_count = response_data.get("eval_count", "?")
                    model = response_data.get("model", "?")

                    print(f"    🧩 Diagnose:")
                    print(f"       Modell:         {model}")
                    print(f"       Prompt-Tokens:  {prompt_tokens}")
                    print(f"       Antwort-Tokens: {eval_count}")
                    print(f"       Abbruchgrund:   {reason}")

                    if reason == "Load":
                        time.sleep(2)
                        continue
                    else:
                        error_messages.append(f"Versuch {attempt}: Leere Antwort erhalten. Grund: {reason}")
                        break
                break

        except requests.RequestException as e:
            print(f"❌ Fehler beim Aufruf des Modells {model_name}: {e}")
            error_messages.append(str(e))
            break

    return {
        "output": output,
        "error_messages": error_messages,
        "attempts": attempt
    }

def run_model_test(model_name, prompts):
    global _run_id

    model_dir = os.path.join(config_manager.get_value("RESULTS_DIR"), model_name.replace(":", "_").replace("/", "_"))
    os.makedirs(model_dir, exist_ok=True)

    results = []
    model_statistic = model_statistic_generator.generate(model_name)

    if preload_model(model_name, config_manager.get_value("OLLAMA_HOST")) is False:
        return False

    for fname, json_content in prompts:
        print(f"    🔍 Testing {model_name} → {fname}...")

        prompt_content = json.loads(json_content)
        duration = 0
        joined_output = ""
        response_result = {
            "error_messages": []
        }
        error_msg = None

        current_prompts = generate_prompt_list(prompt_content)
        for prompt in current_prompts:
            prompt = prompt.strip()

            try:
                start = time.time()

                joined_output += "\n\nAufgabe: " + prompt
                
                response_result = call_model(model_name, joined_output)
                joined_output += "\n\nAntwort: " + response_result["output"]

                duration += time.time() - start

            except Exception as e:
                print(f"    ❌ ... Testing {model_name} → {fname} failed: {e}")
                error_msg = f"Fehler beim Request: {e}"

        print(f"    ✅ ... Testing {model_name} → {fname} finished in {duration} seconds.")

        result_path = os.path.join(model_dir, fname.replace(".json", ".output.txt"))
         
        scores = {
            "verständnis": 0.0,
            "qualität": 0.0,
            "vollständigkeit": 0.0,
            "laufzeit": float(duration),
            "konsistenz": 0.0,
            "linter_score": 0.0,
            "edit_score": 0.0,
            "kommentar": "," . join(response_result.get('error_messages', []))
        }
        average_score = 0
        
        if error_msg == None and not response_result["error_messages"]:
            scores  = evaluator.evaluate_response_locally(joined_output, duration, prompt_content.get('evaluation_instruction', None))
            average_score = average_score_calculator.calculate_average_score(scores)
        

        result = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'run_id': _run_id,
            'fname': fname,
            'model': model_name,
            'error': error_msg,
            'duration': float(duration),
            'chat': joined_output,
            'result_path': result_path,
            'metadata': model_statistic,
            'scores': ensure_float_values_in_scores(scores),
            'average_score': float(average_score),
            'token_statistic': token_statistic.calculate_token_statistic(model_name, joined_output, duration)
        }

        results.append(result)

        elk.log_result(model_name, result)
        
        with open(result_path, "w") as f:
            if error_msg:
                 f.write(f"ERROR: {error_msg}\n")
            else:
                f.write(joined_output)

    generate_command_run_report.save_markdown_report(model_name, results)

    return results

def ensure_float_values_in_scores(scores: dict) -> dict:
    converted_scores = {}
    for key, value in scores.items():
        try:
            converted_scores[key] = float(value)
        except (TypeError, ValueError):
            # Skippe ungültige Werte
            continue
    return converted_scores

def generate_prompt_list(json_content: object) -> str:

    prompt_list = []

    if json_content.get("prompts") != None:
        for prompt in json_content.get("prompts"):
            prompt_list.append(generate_prompt(prompt))
    else:
        prompt_list.append(generate_prompt(json_content))

    return prompt_list

def generate_prompt(prompt_entry: object) -> str:
    prompt_content = ""
    if prompt_entry.get("prompt") != None:
        prompt_content += "\n\n" + prompt_entry["prompt"]

    if prompt_entry.get("prompt_file") != None:
        prompt_content += "\n\n" + load_prompt_file(prompt_entry["prompt_file"])

    if prompt_entry.get("code") != None:
        prompt_content += "\n\n" + prompt_entry["code"]

    if prompt_entry.get("code_file") != None:
        prompt_content += "\n\n" + load_code_file(prompt_entry["code_file"])

    return prompt_content

def load_prompt_file(prompt_file: str) -> str:
    with open(os.path.join(config_manager.get_value("PROMPTS_DIR"), prompt_file), "r") as f:
        return f.read()

def load_code_file(code_file: str) -> str:
    with open(os.path.join(config_manager.get_value("SNIPPETS_DIR"), code_file), "r") as f:
        return f.read()

def main():
    global _run_id

    try:
        selected_testcases = menu.display_menu()

        prepare_application();

        models = list_models()
        prompts = load_prompts(selected_testcases)

        all_results = {}
        _run_id = str(uuid.uuid4())

        for model in models:
            results = run_model_test(model, prompts)
            all_results[model] = results

        generate_summary_report.generate_markdown_report_summary(all_results, _run_id)
    except KeyboardInterrupt:
        print("\n\n🚪 Abbruch durch Benutzer (Strg+C). Auf Wiedersehen!")
        exit(0)

if __name__ == "__main__":
    main()
