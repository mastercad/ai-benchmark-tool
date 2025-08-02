# 🧪 Ollama Model Benchmark Tool (PHP/Symfony fokussiert)

Dieses Projekt dient der automatisierten Bewertung und dem Vergleich unterschiedlicher Ollama-Modelle hinsichtlich ihrer Eignung für das Programmieren – insbesondere mit **PHP und Symfony**.

Ziel ist es, Modelle anhand von Prompts und Codeaufgaben zu beurteilen – inklusive Qualität, Editierverhalten, Laufzeit und Linter-Ergebnis.

---

## ⚙️ Konfiguration

Die zentrale Konfiguration liegt in `config.py`. Wichtige Punkte:

| Einstellung        | Zweck                                                               |
|--------------------|----------------------------------------------------------------------|
| `OLLAMA_HOST`      | Host-Adresse des Modellservers (z. B. Jetson AGX)                   |
| `EVALUATOR_HOST`   | Optional: eigener Host für Bewertungsmodell                         |
| `PROMPT_DIR`       | Verzeichnis mit Prompt-Dateien                                      |
| `RESULTS_DIR`      | Ausgabeverzeichnis für Modellantworten                              |
| `REPORTS_DIR`      | Zielordner für automatisch generierte Markdown-Reports              |

---

## 📁 Eingabestruktur

In `input/requests/` können `.json`-Dateien mit Prompt-Definitionen abgelegt werden.

### Beispiel mit einfachem Prompt

```json
    {
      "type": "refactoring",
      "prompt": "Ersetze den Mailversand durch SwiftMailer.",
      "code_file": "snippets/03_mailer_original.php"
    }
```

### Beispiel mit mehreren Prompts

```json
    {
      "type": "chat_test",
      "prompts": [
        "prompts/01_intro.txt",
        "prompts/02_followup.txt",
        "prompts/03_korrektur.txt"
      ],
      "code_file": "snippets/base_code.php"
    }
```

| Feld           | Bedeutung                                                                 |
|----------------|---------------------------------------------------------------------------|
| `prompt`       | Direkter Text als Prompt                                                  |
| `prompt_file`  | Externe Datei mit dem Prompt (wird bevorzugt verwendet)                   |
| `prompts`      | Liste von Prompt-Dateien (sequentieller Ablauf)                          |
| `code`         | Direkt eingebetteter Code                                                 |
| `code_file`    | Datei mit vorhandenem Code (z. B. für Editieraufgaben)                   |
| `type`         | Freie Typbezeichnung zur Kategorisierung                                  |

---

## ▶️ Ausführung

1. Stelle sicher, dass der Ollama-Server läuft (lokal oder im Netzwerk).
2. Starte das Script:

    ```bash
    python run_tests.py
    ```

3. Die Ergebnisse:
   - Antworten je Modell im Ordner `output/results/<modellname>/`
   - Markdown-Reports im Ordner `output/reports/`

---

## 🐳 Verwendung mit Docker / Docker Compose

Das Benchmark-Tool kann auch vollständig in einem isolierten Container ausgeführt werden – ideal für reproduzierbare Tests oder bei beschränkten Python-Umgebungen.

### 📦 Docker Compose starten

1. Stelle sicher, dass Docker und Docker Compose installiert sind.
2. Starte den Container:

    ```bash
        docker-compose up --build
    ```

3. Der Benchmark läuft automatisch im Container und nutzt die im `config.py` definierten Pfade.

### 🔄 Konfiguration

In der `docker-compose.yml` kannst du anpassen:

- Die `OLLAMA_HOST`-Adresse (z. B. Ollama im Netzwerk oder `host.docker.internal`)
- Die Mount-Pfade für `input/`, `results/`, `reports/`, etc.

Beispiel für ein Mapping im Compose-File:

```yaml
volumes:
  - ./input:/app/input
  - ./outputs/results:/app/outputs/results
  - ./outputs/reports:/app/outputs/reports
```

---

### ✅ Vorteile

- Plattformunabhängig (kein lokales Python nötig)
- Reproduzierbar und CI-fähig
- Klar definierter Ablauf in isolierter Umgebung

---

## 📊 Bewertungskriterien

Das System bewertet automatisch nach folgenden (gewichtbaren) Kriterien:

- Verständnis
- Vollständigkeit
- Laufzeit
- Konsistenz
- Linter (PHP-Syntaxprüfung)
- Editierbarkeit (bei Codeänderungen)
- Kommentar (optional)

---

## 💬 Hinweise

- Ideal zur Evaluation, welches Modell am effektivsten für den aktuellen Anwendungsfall arbeitet (z.B. für **Cline (VSCode)**)
- Vollständig offlinefähig
- Erweiterbar für andere Sprachen

---
