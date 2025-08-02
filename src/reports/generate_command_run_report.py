import os
from datetime import datetime

from src import config_manager

def save_markdown_report(model_name, results):
    report_path = os.path.join(config_manager.get_value("REPORTS_DIR"), f"{model_name.replace(':', '_').replace('/', '_')}.md")
    os.makedirs(config_manager.get_value("REPORTS_DIR"), exist_ok=True)

    with open(report_path, "w") as file:
        file.write(f"# Modellreport: {model_name}\n\n")
        file.write(f"Erstellt am: {datetime.now().isoformat()}\n\n")
        file.write("| Prompt | Score (0–10) | Dauer (Sek.) |\n")
        file.write("|--------|--------------|---------------|\n")

        for result in results:
            fname = result["fname"]
            points = result["scores"]
            duration = round(result["duration"], 2)
            file.write(f"| {fname} | {points} | {duration} |\n")

        file.write("\n")

    print(f"    📄 Report gespeichert unter: {report_path}")
