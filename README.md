# 🧪 Ollama Model Benchmark Tool (PHP/Symfony focused)

This project benchmarks various Ollama models for programming tasks – with a focus on **PHP and Symfony** – by evaluating quality, editability, runtime, and code correctness.

---

## ⚙️ Configuration

All settings are in `config.py`:

| Setting           | Description                                                  |
|-------------------|--------------------------------------------------------------|
| `OLLAMA_HOST`     | Model host (e.g. your Jetson AGX or local Ollama server)     |
| `EVALUATOR_HOST`  | Optional: separate host running the evaluation model         |
| `PROMPT_DIR`      | Folder with plain text prompt files                          |
| `RESULTS_DIR`     | Output folder for model responses                            |
| `REPORTS_DIR`     | Output folder for Markdown reports                           |

---

## 📁 Input Format

Place one or more `.json` files in the folder `input/requests/`.

### Single prompt example

```json
    {
      "type": "refactoring",
      "prompt": "Replace the mail function with SwiftMailer.",
      "code_file": "snippets/03_mailer_original.php"
    }
```

### Multi-step prompt example

```json
    {
      "type": "chat_test",
      "prompts": [
        "prompts/01_intro.txt",
        "prompts/02_followup.txt",
        "prompts/03_fix.txt"
      ],
      "code_file": "snippets/base_code.php"
    }
```

| Field          | Description                                                                 |
|----------------|-----------------------------------------------------------------------------|
| `prompt`       | Inline string prompt                                                        |
| `prompt_file`  | Prompt file to load from disk                                               |
| `prompts`      | List of multiple prompt files (sequential request)                         |
| `code`         | Inline code string                                                          |
| `code_file`    | Path to code file (for edit-based tasks)                                   |
| `type`         | Optional categorization (e.g. "refactoring", "chat_test", etc.)             |

---

## ▶️ Usage

1. Make sure the Ollama model server is running.
2. Run the benchmark tool:

    ```bash
    python run_tests.py
    ```

3. Output:
   - Responses per model in `output/results/<modelname>/`
   - Markdown reports in `output/reports/`

---

## 🐳 Using Docker / Docker Compose

This benchmark can be executed fully inside a Docker container – ideal for reproducible tests or isolated environments.

### 📦 Start with Docker Compose

1. Make sure Docker and Docker Compose are installed.
2. Start the container:

    ```bash
    docker-compose up --build
    ```

3. The benchmark runs automatically inside the container using the settings from `config.py`.

---

### 🔄 Configuration in `docker-compose.yml`

Define volume mounts like this:

```yaml
    volumes:
      - ./input:/app/input
      - ./results:/app/results
      - ./reports:/app/reports
```

Make sure your `config.py` or `.env` defines the Ollama host:

```env
    OLLAMA_HOST=http://host.docker.internal:11434
```

> Note: The Ollama model server must run **outside** the container – e.g., on your host machine or another device on the network.

---

### ✅ Advantages

- No Python required on host
- Reproducible and portable
- Perfect for CI pipelines or remote runs

---

## 📊 Evaluation Criteria

The following categories are scored (weighted):

- Understanding
- Completeness
- Runtime
- Consistency
- Linter (PHP syntax)
- Edit accuracy
- Optional comment

---

## 💡 Notes

- Suitable for comparing models for use with (for example) with **Cline (VSCode)**
- Fully offline capable
- Modular, extendable, and open for other languages
