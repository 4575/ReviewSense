
from .models import Review, AspectSentiment
from ml.predictor import analyze_review, predict_sentiments


def save_reviews(product, rows):

    review_texts = [
        row["review_text"].strip()
        for row in rows
    ]

    # Predict all reviews together in one batch.
    predictions = predict_sentiments(review_texts)

    review_objects = []

    for row, prediction in zip(rows, predictions):

        review_objects.append(
            Review(
                product=product,
                text=row["review_text"].strip(),
                rating=row.get("rating"),
                review_date=row.get("date"),
                sentiment=prediction["sentiment"],
                confidence=prediction["confidence"],
            )
        )

    # Save all reviews together.
    saved_reviews = Review.objects.bulk_create(review_objects)

    aspect_objects = []

    for review in saved_reviews:

        result = analyze_review(review.text)

        for aspect, details in result["aspects"].items():

            aspect_objects.append(
                AspectSentiment(
                    review=review,
                    aspect=aspect,
                    sentiment=details["sentiment"],
                )
            )

    # Save all aspect results together.
    AspectSentiment.objects.bulk_create(aspect_objects)

    return saved_reviews
