import os 

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://192.168.178.23:11434")
EVALUATOR_HOST = os.environ.get("EVALUATOR_HOST", "http://host.docker.internal:11434")
EVALUATOR_MODEL = "mistral:7b-instruct"
REQUESTS_DIR = "var/input/requests"
PROMPTS_DIR = "var/input/prompts"
SNIPPETS_DIR = "var/input/snippets"
RESULTS_DIR = "var/output/results"
REPORTS_DIR = "var/output/reports"
ELK_LOG_DIR = "var/output/logs"
TIMEOUT = "120"
