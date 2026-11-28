# ReviewSense

ReviewSense is a Django-based customer review analysis platform that helps businesses understand customer feedback through sentiment analysis and aspect-level insights.

Instead of manually reading hundreds of customer reviews, users can analyze feedback, identify recurring issues, and understand how customers feel about different aspects of a product.

## Features

- **User Authentication:** Secure registration, login, and logout.
- **Product Management:** Create, view, update, and delete products.
- **Overall Sentiment Analysis:** Classify customer reviews as positive, negative, or neutral.
- **Aspect-Based Sentiment Analysis:** Identify sentiment towards specific aspects such as battery, delivery, price, quality, and packaging.
- **Live Review Analyzer:** Analyze customer feedback instantly.
- **CSV Import:** Upload multiple customer reviews for batch analysis.
- **Sentiment Dashboard:** View overall sentiment distribution and aspect-level insights.
- **Top Issues Identification:** Highlight aspects receiving negative feedback.
- **Monthly Sentiment Trends:** Track changes in positive feedback over time.












## Tech Stack

### Backend
- Python
- Django

### Machine Learning
- Scikit-learn
- TF-IDF Vectorization
- Logistic Regression
- Linear Support Vector Machine (SVM)
- Multinomial Naive Bayes
- Joblib

### Data Processing
- Pandas
- NumPy

### Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript
- Chart.js

### Database
- SQLite

### Testing
- Pytest
- Django Test Framework



## Machine Learning Approach

ReviewSense uses a machine learning pipeline to classify customer reviews into three sentiment categories:

- Positive
- Negative
- Neutral

### 1. Data Preprocessing

- Removed missing and invalid ratings.
- Removed empty review texts and duplicate records.
- Converted ratings into sentiment labels:
  - 1–2 stars: Negative
  - 3 stars: Neutral
  - 4–5 stars: Positive

### 2. Feature Extraction

TF-IDF (Term Frequency–Inverse Document Frequency) converts review text into numerical features that machine learning models can understand.

### 3. Model Training

Three classification algorithms were evaluated:

- Logistic Regression
- Linear Support Vector Machine
- Multinomial Naive Bayes

The dataset was divided into training and testing sets using a stratified split.

Macro F1-score was used to compare model performance because the dataset contains an imbalanced distribution of sentiment classes.

### 4. Model Selection

Logistic Regression achieved the highest macro F1-score and was selected as the final model.

The trained TF-IDF and classification pipeline is saved using Joblib and loaded by the Django application for predictions.

### 5. Aspect-Based Sentiment Analysis

A rule-based aspect detection system identifies feedback related to:

- Battery
- Delivery
- Price
- Quality
- Packaging

The review is divided into clauses, and clauses containing aspect keywords are analyzed separately.

A hybrid rule-based correction layer handles certain explicit positive, negative, and negated expressions to improve aspect-level predictions.


## Model Evaluation

Three machine learning algorithms were evaluated using Macro F1-score.

| Model | Macro F1-Score |
|---|---:|
| Logistic Regression | 0.5137 |
| Linear SVM | 0.4086 |
| Multinomial Naive Bayes | 0.3046 |

### Selected Model: Logistic Regression

Logistic Regression achieved the highest Macro F1-score of **0.5137** among the evaluated models.

Macro F1-score was preferred over accuracy because it gives equal importance to each sentiment class, including minority classes.

### Dataset Distribution

The cleaned dataset contained 907 reviews.

| Sentiment | Number of Reviews |
|---|---:|
| Positive | 765 |
| Negative | 72 |
| Neutral | 70 |

The dataset is significantly imbalanced, which affects the model's ability to identify minority sentiment classes.

The evaluation results highlight the challenges of sentiment classification with limited and imbalanced training data.



## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ReviewSense

## Limitations

- The model was trained on a relatively small dataset.
- The dataset contains significantly more positive reviews than negative and neutral reviews.
- Minority sentiment classes have lower classification performance.
- Aspect detection currently relies on predefined keywords.
- The rule-based correction layer handles selected expressions and does not fully understand complex language, sarcasm, or all forms of negation.
- Model confidence scores should not be interpreted as calibrated probabilities.

## Future Improvements

- Train on larger and more balanced review datasets.
- Improve aspect detection using NLP techniques.
- Explore advanced models for better sentiment classification.
- Add support for more product aspects.
- Improve handling of sarcasm and complex negation.
- Deploy the application to a cloud platform.

## Author

Developed as a portfolio project to explore Django web development, machine learning, natural language processing, and data visualization.


## Application Screenshots

### Product Analytics Dashboard
![Product Dashboard](screenshots/product-dashboard.png)

### Top Issues to Fix
![Top Issues](screenshots/top-issues.png)

### Monthly Sentiment Trends
![Sentiment Trends](screenshots/sentiment-trends.png)