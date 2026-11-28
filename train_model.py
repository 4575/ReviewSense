
import os

import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB

from sklearn.metrics import (
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR, "data", "raw", "reviews.csv"
)

ML_DIR = os.path.join(BASE_DIR, "ml")
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(ML_DIR, exist_ok=True)


# 1. Load dataset
df = pd.read_csv(DATASET_PATH)

print("Original dataset shape:", df.shape)


# 2. Select required columns
df = df[["reviews.text", "reviews.rating", "reviews.date"]].copy()

df.columns = ["review_text", "rating", "date"]


# 3. Clean the dataset
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

df = df.dropna(subset=["review_text", "rating"])

df["review_text"] = df["review_text"].astype(str)

df = df[
    df["review_text"].str.strip().ne("")
    & df["rating"].between(1, 5)
].copy()

# Remove obvious text-extraction artifacts
df = df[
    df["review_text"].str.strip().str.casefold() != "read more"
].copy()


# 4. Convert star ratings into sentiment labels
def get_sentiment(rating):
    if rating >= 4:
        return "positive"
    elif rating == 3:
        return "neutral"
    else:
        return "negative"


df["sentiment"] = df["rating"].apply(get_sentiment)


# 5. Remove conflicting duplicate reviews
rating_counts = df.groupby("review_text")["sentiment"].nunique()

conflicting_reviews = rating_counts[
    rating_counts > 1
].index

df = df[
    ~df["review_text"].isin(conflicting_reviews)
].copy()


# 6. Remove remaining exact duplicate reviews
df = df.drop_duplicates(
    subset=["review_text"],
    keep="first"
).reset_index(drop=True)


print("\nDataset after cleaning:", df.shape)

print("\nSentiment distribution:")
print(df["sentiment"].value_counts())


# 7. Separate features and labels
X = df["review_text"]
y = df["sentiment"]


# 8. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))


# 9. Define the three machine learning models
models = {
    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        random_state=42
    ),

    "Linear SVM": LinearSVC(
        class_weight="balanced",
        random_state=42
    ),

    "Naive Bayes": MultinomialNB(
        alpha=0.5
    )
}


# 10. Train and compare models
results = {}

for model_name, classifier in models.items():

    pipeline = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=20000,
                min_df=2,
                max_df=0.95,
                sublinear_tf=True,
                stop_words=None
            )
        ),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    score = f1_score(
        y_test,
        predictions,
        average="macro"
    )

    results[model_name] = {
        "pipeline": pipeline,
        "score": score,
        "predictions": predictions
    }

    print(f"\n{model_name} Macro F1: {score:.4f}")


# 11. Display model comparison
print("\nMODEL COMPARISON")

for model_name, result in sorted(
    results.items(),
    key=lambda item: item[1]["score"],
    reverse=True
):
    print(f"{model_name}: {result['score']:.4f}")


# 12. Select the best model
best_model_name = max(
    results,
    key=lambda name: results[name]["score"]
)

best_result = results[best_model_name]

best_pipeline = best_result["pipeline"]
best_predictions = best_result["predictions"]

print("\nBest Model:", best_model_name)
print("Best Macro F1:", round(best_result["score"], 4))


# 13. Print classification report
print("\nCLASSIFICATION REPORT")

print(
    classification_report(
        y_test,
        best_predictions,
        labels=["negative", "neutral", "positive"],
        zero_division=0
    )
)


# 14. Generate confusion matrix
class_labels = ["negative", "neutral", "positive"]

matrix = confusion_matrix(
    y_test,
    best_predictions,
    labels=class_labels
)

display = ConfusionMatrixDisplay(
    confusion_matrix=matrix,
    display_labels=class_labels
)

fig, ax = plt.subplots(figsize=(7, 6))

display.plot(
    ax=ax,
    cmap="Blues",
    values_format="d"
)

ax.set_title(f"Confusion Matrix - {best_model_name}")

plt.tight_layout()

confusion_path = os.path.join(
    ML_DIR,
    "confusion_matrix.png"
)

plt.savefig(confusion_path, dpi=300)

plt.close()


# 15. Save the complete best pipeline
model_path = os.path.join(
    ML_DIR,
    "sentiment_model.joblib"
)

joblib.dump(best_pipeline, model_path)


# 16. Export 200 unseen test reviews
if len(X_test) < 200:
    raise ValueError(
        "Not enough test reviews to export 200 samples."
    )

sample_reviews = df.loc[
    X_test.index,
    ["review_text", "rating", "date"]
].sample(
    n=200,
    random_state=42
)

sample_path = os.path.join(
    DATA_DIR,
    "sample_reviews.csv"
)

sample_reviews.to_csv(
    sample_path,
    index=False
)


print("\nTRAINING COMPLETED SUCCESSFULLY")

print("Saved model:", model_path)
print("Saved confusion matrix:", confusion_path)
print("Saved sample reviews:", sample_path)
