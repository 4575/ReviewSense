
import re


# Keywords used to identify the aspect being discussed.
ASPECT_KEYWORDS = {
    "battery": [
        "battery",
        "battery life",
        "charging",
        "charge",
        "recharge",
        "power",
        "drains",
    ],
    "delivery": [
        "delivery",
        "shipping",
        "shipped",
        "arrived",
        "courier",
        "late",
    ],
    "price": [
        "price",
        "cost",
        "expensive",
        "cheap",
        "affordable",
        "value",
        "worth",
    ],
    "quality": [
        "quality",
        "defective",
        "broken",
        "durable",
        "performance",
        "material",
        "poorly made",
    ],
    "packaging": [
        "packaging",
        "package",
        "packaged",
        "box",
        "wrapped",
    ],
}


def find_aspect_clauses(text):
    """
    Find clauses that mention one or more known aspects.

    Returns a list of (aspect, clause) tuples.
    """

    # Split the review into smaller clauses.
    clauses = re.split(
        r"[.!?;,:]+|\b(?:but|however|and)\b",
        text,
        flags=re.IGNORECASE
    )

    results = []

    for clause in clauses:
        clause = clause.strip()

        if not clause:
            continue

        for aspect, keywords in ASPECT_KEYWORDS.items():

            for keyword in keywords:
                pattern = r"\b" + re.escape(keyword) + r"\b"

                if re.search(pattern, clause, flags=re.IGNORECASE):
                    results.append((aspect, clause))
                    break

    return results
