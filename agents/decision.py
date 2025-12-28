# This agent decides what action to take
# It uses business rules, not AI creativity

def decide(performance_data):
    """
    Decides whether a new headline should be generated
    """

    # Need at least 2 headlines to compare
    if len(performance_data) < 2:
        return {"action": "wait"}

    best = performance_data[0]
    worst = performance_data[-1]

    # Business rule thresholds
    MIN_IMPRESSIONS = 50
    MIN_UPLIFT = 0.05  # 5 percent

    if (
        best["impressions"] >= MIN_IMPRESSIONS
        and worst["impressions"] >= MIN_IMPRESSIONS
        and (best["conversion_rate"] - worst["conversion_rate"]) > MIN_UPLIFT
    ):
        return {
            "action": "generate_new",
            "winner": best["text"]
        }

    return {"action": "wait"}
