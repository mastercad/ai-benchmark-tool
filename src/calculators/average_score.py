def calculate_average_score(scores: dict) -> float:
    numeric_values = [v for v in scores.values() if isinstance(v, (int, float))]
    if not numeric_values:
        return 0.0
    return round(sum(numeric_values) / len(numeric_values), 2)