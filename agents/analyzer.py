# This agent analyzes headline performance
# It does not make decisions, only reports facts

def analyze(headlines):
    """
    Input: list of headline ORM objects
    Output: sorted performance summary
    """

    results = []

    for h in headlines:
        if h.impressions > 0:
            conversion_rate = h.accepts / h.impressions
        else:
            conversion_rate = 0

        results.append({
            "id": h.id,
            "text": h.text,
            "impressions": h.impressions,
            "conversion_rate": conversion_rate
        })

    # Sort by best performing headline
    results.sort(key=lambda x: x["conversion_rate"], reverse=True)

    return results
