from src.evaluation import evaluator

def generate(result: dict) -> dict:
    """Generates a new result entry for statistic collection."""

    result['scores'] = evaluator.evaluate_response_locally(result)

    return {}