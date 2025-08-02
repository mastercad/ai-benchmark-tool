import re
import os

from src import config_manager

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

def list_testcases(prompt_dir):
    files = sorted(f for f in os.listdir(prompt_dir) if f.endswith(".json"))
    return files

def parse_selection(input_str, max_index):
    if not input_str:
        return list(range(max_index))  # Alle

    selected = set()
    parts = input_str.split(",")
    for part in parts:
        part = part.strip()
        if "-" in part:
            try:
                start, end = map(int, part.split("-"))
                if start <= end:
                    selected.update(range(start - 1, end))
            except ValueError:
                continue  # Ungültigen Bereich einfach ignorieren
        else:
            try:
                index = int(part)
                selected.add(index - 1)
            except ValueError:
                continue  # Ungültige Zahl ignorieren

    return [i for i in sorted(selected) if 0 <= i < max_index]

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    clear_screen()
        
    print(f"\n{Colors.BOLD}{Colors.OKGREEN}🔧 KI-Benchmarktool Konfiguration{Colors.ENDC}\n")
    
    config_manager.load_config()

    for key, current_value in config_manager.get_config().items():
        prompt = f"{Colors.OKBLUE}{key}{Colors.ENDC} [{Colors.WARNING}{current_value}{Colors.ENDC}]: "
        user_input = input(prompt).strip()
        if not user_input.strip(): 
            user_input = current_value

        if user_input != current_value:
            config_manager.update_config(key, user_input)

    print(f"\n{Colors.BOLD}{Colors.OKCYAN}📂 Verfügbare Testfälle:{Colors.ENDC}")
    testcases = list_testcases(config_manager.get_value("REQUESTS_DIR"))
    for index, testcase in enumerate(testcases, 1):
        print(f"  {Colors.OKGREEN}{index}.{Colors.ENDC} {testcase}")

    prompt_selection = (f"\n{Colors.BOLD}Welche Testfälle ausführen?{Colors.ENDC} "
                        f"({Colors.WARNING}z. B. 1,3-4 oder Enter für alle{Colors.ENDC}): ")
    selection_input = input(prompt_selection).strip()

    selected_indices = parse_selection(selection_input, len(testcases))
    selected_testcases = [testcases[index] for index in selected_indices]

    print(f"\n{Colors.OKGREEN}Ausgewählte Testfälle:{Colors.ENDC} {', '.join(selected_testcases) if selected_testcases else 'Alle'}\n")

    return selected_testcases
