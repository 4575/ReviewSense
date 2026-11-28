from ml.predictor import analyze_review


def test_late_delivery_is_negative():
    result = analyze_review("The delivery was late.")

    assert result["aspects"]["delivery"]["sentiment"] == "negative"


def test_damaged_packaging_is_negative():
    result = analyze_review("The package was damaged.")

    assert result["aspects"]["packaging"]["sentiment"] == "negative"


def test_negation_is_handled():
    result = analyze_review("The delivery was not late.")

    assert result["aspects"]["delivery"]["sentiment"] == "positive"


def test_positive_quality_is_detected():
    result = analyze_review("The product quality is excellent.")

    assert result["aspects"]["quality"]["sentiment"] == "positive"