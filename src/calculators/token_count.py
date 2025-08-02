import tiktoken

def calculate_token_count(text: str, tokenizer_name: str) -> int:
    try:
        enc = tiktoken.get_encoding(tokenizer_name)
        return len(enc.encode(text))
    except Exception as e:
        print(f"⚠️ Fehler beim Tokenzählen mit '{tokenizer_name}': {e}")
        return -1