import datetime
from pathlib import Path
from datetime import datetime

from src.calculators import average_score
from src import config_manager

def generate_markdown_report_summary(results_by_model: dict [str, dict], run_id: str):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    report_file = Path(config_manager.get_value("REPORTS_DIR")) / f"summary_report_{timestamp}_{run_id}.md"

    with open(report_file, "w") as file:
        file.write(f"# 📊 Modellvergleich – {timestamp}\n\n")

        for model_name, results in results_by_model.items():
            file.write(f"## 🤖 Modell: `{model_name}`\n\n")

            for result in results:
                file.write(f"{result['chat']}\n")

                score = result["scores"]
                avg_score = average_score.calculate_average_score(result["scores"])
                file.write("| Qualität | Verständnis | Vollständigkeit | Laufzeit | Konsistenz | Edit | Linter | Ø Score |\n")
                file.write("|----------|-------------|-----------------|----------|------------|------|--------|---------|\n")
                file.write(
                    f"| {score['qualität']} | {score['verständnis']} | {score['vollständigkeit']} | "
                    f"{score['laufzeit']} | {score['konsistenz']} | {score['edit_score']} | {score['linter_score']} | {avg_score:.1f} |\n"
                )

            file.write("\n")

    print(f"📄 Summary Report gespeichert unter: {report_file}")
