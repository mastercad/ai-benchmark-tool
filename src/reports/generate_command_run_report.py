import os
from datetime import datetime

from config.app_config import REPORTS_DIR

def save_markdown_report(model_name, results):
    report_path = os.path.join(REPORTS_DIR, f"{model_name.replace(':', '_').replace('/', '_')}.md")
    os.makedirs(REPORTS_DIR, exist_ok=True)

    with open(report_path, "w") as f:
        f.write(f"# Modellreport: {model_name}\n\n")
        f.write(f"Erstellt am: {datetime.now().isoformat()}\n\n")
        f.write("| Prompt | Score (0–10) | Dauer (Sek.) |\n")
        f.write("|--------|--------------|---------------|\n")

        for result in results:
            fname = result["fname"]
            points = result["scores"]
            duration = round(result["duration"], 2)
            f.write(f"| {fname} | {points} | {duration} |\n")

        f.write("\n")