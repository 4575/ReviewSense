import re
from pathlib import Path

import joblib

from ml.aspects import find_aspect_clauses


# Load the trained model once when this module is imported.
MODEL_PATH = Path(__file__).resolve().parent / "sentiment_model.joblib"

model = joblib.load(MODEL_PATH)


def _predict_with_probabilities(texts):
    """
    Predict sentiment and class probabilities for multiple texts.
    """

    if not texts:
        return []

    probabilities = model.predict_proba(texts)
    classes = list(model.classes_)

    results = []

    for row in probabilities:
        probability_by_class = {
            sentiment: float(probability)
            for sentiment, probability in zip(classes, row)
        }

        predicted_sentiment = max(
            probability_by_class,
            key=probability_by_class.get
        )

        results.append({
            "sentiment": predicted_sentiment,
            "confidence": probability_by_class[predicted_sentiment],
            "probabilities": probability_by_class,
        })

    return results


def predict_sentiment(text):
    """
    Predict the sentiment of one review.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Review text cannot be empty.")

    return _predict_with_probabilities([text])[0]


def predict_sentiments(texts):
    """
    Predict the sentiment of multiple reviews in one batch.
    """

    return _predict_with_probabilities(texts)


def apply_aspect_rules(aspect, clause, prediction):
    negative_words = [
        "late", "delayed", "broken", "defective",
        "terrible", "poor", "damaged", "disappointing",
        "stopped working", "not working", "doesn't work",
        "does not work", "bad"
    ]

    positive_words = [
        "excellent", "great", "good", "perfect",
        "amazing", "fast", "quick", "durable"
    ]

    text = clause.lower()

    # Check for negation before negative words.
    for word in negative_words:
        pattern = (
            r"\b(?:not|never|no longer)\s+"
            + re.escape(word)
            + r"\b"
        )

        if re.search(pattern, text):
            return {
                "sentiment": "positive",
                "confidence": prediction["confidence"]
            }

    # Check for negative expressions.
    if any(
        re.search(r"\b" + re.escape(word) + r"\b", text)
        for word in negative_words
    ):
        return {
            "sentiment": "negative",
            "confidence": max(prediction["confidence"], 0.70)
        }

    # Check for positive expressions.
    if any(
        re.search(r"\b" + re.escape(word) + r"\b", text)
        for word in positive_words
    ):
        return {
            "sentiment": "positive",
            "confidence": prediction["confidence"]
        }

    return {
        "sentiment": prediction["sentiment"],
        "confidence": prediction["confidence"]
    }


def analyze_review(text):
    """
    Analyze the overall sentiment and sentiment of each detected aspect.
    """

    overall_result = predict_sentiment(text)

    aspect_clauses = find_aspect_clauses(text)

    # Collect all clauses belonging to each aspect.
    aspect_texts = {}

    for aspect, clause in aspect_clauses:
        aspect_texts.setdefault(aspect, []).append(clause)

    # Predict all aspect clauses together.
    all_clauses = [
        clause
        for clauses in aspect_texts.values()
        for clause in clauses
    ]

    clause_predictions = _predict_with_probabilities(all_clauses)

    aspects = {}
    prediction_index = 0

    for aspect, clauses in aspect_texts.items():

        predictions = clause_predictions[
            prediction_index:prediction_index + len(clauses)
        ]

        prediction_index += len(clauses)

        # Average the class probabilities for repeated aspect mentions.
        classes = list(model.classes_)

        average_probabilities = {
            sentiment: sum(
                prediction["probabilities"][sentiment]
                for prediction in predictions
            ) / len(predictions)
            for sentiment in classes
        }

        predicted_sentiment = max(
            average_probabilities,
            key=average_probabilities.get
        )

        prediction = {
            "sentiment": predicted_sentiment,
            "confidence": average_probabilities[predicted_sentiment],
        }

        corrected_prediction = apply_aspect_rules(
            aspect,
            " ".join(clauses),
            prediction
        )

        aspects[aspect] = {
            "sentiment": corrected_prediction["sentiment"],
            "confidence": corrected_prediction["confidence"],
            "evidence": clauses,
        }

    return {
        "overall": {
            "sentiment": overall_result["sentiment"],
            "confidence": overall_result["confidence"],
        },
        "aspects": aspects,
    }
