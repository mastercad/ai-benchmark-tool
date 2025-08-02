import datetime
from pathlib import Path
from datetime import datetime

from src.calculators import average_score
from config.app_config import REPORTS_DIR

def generate_markdown_report_summary(results_by_model):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    report_file = Path(REPORTS_DIR) / f"report_{timestamp}.md"

    with open(report_file, "w") as f:
        f.write(f"# 📊 Modellvergleich – {timestamp}\n\n")

        for model_name, results in results_by_model.items():
            f.write(f"## 🤖 Modell: `{model_name}`\n\n")
            f.write("| Chat | Verständnis | Vollständigkeit | Laufzeit | Konsistenz | Edit | Linter | Ø Score |\n")
            f.write("|--------|-------------|------------------|----------|------------|--------|--------|---------|\n")

            for r in results:
                s = r["scores"]
                avg_score = average_score.calculate_average_score(r["scores"])
                f.write(
                    f"| {r['chat']} | {s['verständnis']} | {s['vollständigkeit']} | "
                    f"{s['laufzeit']} | {s['konsistenz']} | {r['edit_score']} | {s['linter_score']} | {avg_score:.1f} |\n"
                )

            f.write("\n")

    print(f"📄 Report gespeichert unter: {report_file}")
