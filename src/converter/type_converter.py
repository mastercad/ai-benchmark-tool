def to_bool(val):
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        return val.strip().lower() in ("true", "1", "yes", "on")
    return bool(val)

def to_int(val, default=0):
    try:
        return int(val)
    except (ValueError, TypeError):
        return default