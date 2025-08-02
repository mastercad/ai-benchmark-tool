import re
import os

CONFIG_FILE = "config/app_config.py"

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'      # Reset
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def read_config():
    config = {}
    original_lines = {}

    with open(CONFIG_FILE, "r") as f:
        for line in f:
            match_env = re.match(r'^(\w+)\s*=\s*os\.environ\.get\([\'"]\w+[\'"],\s*[\'"](.+)[\'"]\)', line)
            match_plain = re.match(r'^(\w+)\s*=\s*[\'"]?(.+?)[\'"]?\s*(#.*)?$', line)

            if match_env:
                key, default = match_env.groups()
                config[key] = default.strip()
                original_lines[key] = line
            elif match_plain:
                key, value, _ = match_plain.groups()
                config[key] = value.strip()
                original_lines[key] = line

    return config, original_lines


def write_config(updated_config, original_lines):
    with open(CONFIG_FILE, "w") as f:

        f.write('import os \n\n')

        for key in original_lines:
            original = original_lines[key]
            new_value = updated_config[key]

            if "os.environ.get" in original:
                updated_line = re.sub(
                    r'os\.environ\.get\((["\']\w+["\']),\s*["\'].*?["\']\)',
                    f'os.environ.get(\\1, "{new_value}")',
                    original
                )
                f.write(updated_line)
            else:
                f.write(f'{key} = "{new_value}"\n')

def list_testcases(prompt_dir):
    files = sorted(f for f in os.listdir(prompt_dir) if f.endswith(".json"))
    return files

def parse_selection(input_str, total):
    selected = set()
    if not input_str.strip():
        return list(range(total))  # Alle
    parts = input_str.split(",")
    for part in parts:
        if "-" in part:
            start, end = map(int, part.split("-"))
            selected.update(range(start - 1, end))
        else:
            selected.add(int(part.strip()) - 1)
    return sorted([i for i in selected if 0 <= i < total])

def display_menu():
    print(f"\n{Colors.BOLD}{Colors.OKGREEN}🔧 KI-Benchmarktool Konfiguration{Colors.ENDC}\n")
    
    updated_config = {}

    config, original_lines = read_config()

    for key, current_value in config.items():
        prompt = f"{Colors.OKBLUE}{key}{Colors.ENDC} [{Colors.WARNING}{current_value}{Colors.ENDC}]: "
        user_input = input(prompt).strip()
        updated_config[key] = user_input if user_input else current_value

    write_config(updated_config, original_lines)

    print(f"\n{Colors.BOLD}{Colors.OKCYAN}📂 Verfügbare Testfälle:{Colors.ENDC}")
    testcases = list_testcases(config["REQUESTS_DIR"])
    for i, tc in enumerate(testcases, 1):
        print(f"  {Colors.OKGREEN}{i}.{Colors.ENDC} {tc}")

    prompt_selection = (f"\n{Colors.BOLD}Welche Testfälle ausführen?{Colors.ENDC} "
                        f"({Colors.WARNING}z. B. 1,3-4 oder Enter für alle{Colors.ENDC}): ")
    selection_input = input(prompt_selection).strip()

    selected_indices = parse_selection(selection_input, len(testcases))
    selected_files = [testcases[i] for i in selected_indices]

    config["SELECTED_TESTCASES"] = selected_files

    print(f"\n{Colors.OKGREEN}Ausgewählte Testfälle:{Colors.ENDC} {', '.join(selected_files) if selected_files else 'Alle'}\n")

    return config
